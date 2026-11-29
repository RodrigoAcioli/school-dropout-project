"""PASSO 1 e 2: cria o banco, gera 500 alunos (dados de 6 meses), treina o modelo e salva as previsões."""
import sqlite3, numpy as np, pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

rng = np.random.default_rng(42)
N, MESES = 500, 6
CURSOS = ["Administração", "Direito", "Engenharia", "Pedagogia", "Sistemas"]

# ---------- BANCO DE DADOS ----------
db = sqlite3.connect("evasao.db")
db.executescript("""
DROP TABLE IF EXISTS alunos; DROP TABLE IF EXISTS registros_mensais; DROP TABLE IF EXISTS predicoes;
CREATE TABLE alunos (id INTEGER PRIMARY KEY, nome TEXT, curso TEXT, trabalha INTEGER, evadiu INTEGER);
CREATE TABLE registros_mensais (aluno_id INTEGER, mes INTEGER, frequencia REAL, nota REAL,
                                atraso_mensalidade REAL, acessos REAL);
CREATE TABLE predicoes (aluno_id INTEGER, risco REAL, nivel TEXT, motivo TEXT);
""")

# ---------- DADOS SIMULADOS ----------
for i in range(1, N + 1):
    evade = rng.random() < 0.30
    em_queda = rng.random() < (0.85 if evade else 0.12)   # alguns "falsos alarmes" para não ficar fácil demais
    freq, nota, atraso, acesso = rng.normal(88, 6), rng.normal(7, 1), max(0, rng.normal(2, 2)), rng.normal(20, 5)
    db.execute("INSERT INTO alunos VALUES (?,?,?,?,?)",
               (i, f"Aluno {i:03d}", CURSOS[i % 5], int(rng.random() < (0.55 if evade else 0.35)), int(evade)))
    for m in range(1, MESES + 1):
        if em_queda:
            freq -= rng.uniform(1, 5); nota -= rng.uniform(0.1, 0.5)
            atraso += rng.uniform(0, 6); acesso -= rng.uniform(0.5, 3)
        else:
            freq += rng.normal(0, 1.5); nota += rng.normal(0, 0.2)
            atraso += rng.normal(0, 1.5); acesso += rng.normal(0, 1.5)
        db.execute("INSERT INTO registros_mensais VALUES (?,?,?,?,?,?)",
                   (i, m, float(np.clip(freq, 0, 100)), float(np.clip(nota, 0, 10)),
                    float(max(atraso, 0)), float(max(acesso, 0))))
db.commit()

# ---------- FEATURES TEMPORAIS ----------
# Diferencial: além da média, medimos a TENDÊNCIA (inclinação) de cada indicador ao longo dos meses.
reg = pd.read_sql("SELECT * FROM registros_mensais", db)
alunos = pd.read_sql("SELECT * FROM alunos", db).set_index("id")
cols = ["frequencia", "nota", "atraso_mensalidade", "acessos"]
linhas = {}
for aid, g in reg.groupby("aluno_id"):
    g = g.sort_values("mes"); f = {}
    for c in cols:
        f[f"{c}_media"] = g[c].mean()
        f[f"{c}_tendencia"] = np.polyfit(g["mes"], g[c], 1)[0]
    linhas[aid] = f
X = pd.DataFrame.from_dict(linhas, orient="index"); X["trabalha"] = alunos["trabalha"]
y = alunos["evadiu"]

# ---------- TREINO / TESTE ----------
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
modelo = GradientBoostingClassifier(random_state=42).fit(X_tr, y_tr)
print("=== RESULTADO NO TESTE (100 alunos que o modelo nunca viu) ===")
print(classification_report(y_te, modelo.predict(X_te), target_names=["Permanece", "Evade"]))

# ---------- MOTIVO PRINCIPAL DE CADA ALUNO ----------
TEXTO = {"frequencia_media": "Baixa frequência", "frequencia_tendencia": "Frequência caindo mês a mês",
         "nota_media": "Notas baixas", "nota_tendencia": "Notas caindo mês a mês",
         "atraso_mensalidade_media": "Mensalidade atrasada", "atraso_mensalidade_tendencia": "Atrasos na mensalidade aumentando",
         "acessos_media": "Pouco acesso à plataforma", "acessos_tendencia": "Acessos à plataforma caindo",
         "trabalha": "Aluno trabalha"}
imp = pd.Series(modelo.feature_importances_, index=X.columns)
sentido = np.sign(X.apply(lambda col: np.corrcoef(col, y.loc[X.index])[0, 1]))   # +1 = quanto maior, mais risco
z = (X - X.mean()) / X.std()
contrib = z.mul(sentido).mul(imp)

risco = modelo.predict_proba(X)[:, 1]
for aid, r in zip(X.index, risco):
    nivel = "alto" if r >= 0.6 else "medio" if r >= 0.3 else "baixo"
    motivo = TEXTO[contrib.loc[aid].idxmax()] if nivel != "baixo" else "Sem sinais de alerta"
    db.execute("INSERT INTO predicoes VALUES (?,?,?,?)", (int(aid), float(r), nivel, motivo))
db.commit(); db.close()
print("Padrões mais importantes para o modelo:\n", imp.sort_values(ascending=False).head(4).round(3))
print("\nBanco 'evasao.db' pronto!")