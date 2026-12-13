# 🎓 Sistema Inteligente de Previsão de Evasão Escolar

Sistema que usa **Machine Learning** para identificar, de forma antecipada, alunos com maior chance de abandonar os estudos, apoiando a equipe pedagógica a agir antes que o problema aconteça.

> ⚠️ Os dados deste repositório são **fictícios** (gerados por script) e servem apenas para fins de estudo.

---

## 📌 Sobre o projeto

A escola cadastra os dados dos alunos (faltas, notas, reprovações etc.). Um modelo de **Random Forest**, treinado com alunos do passado, calcula a **probabilidade de evasão** dos alunos atuais. O resultado aparece em um **dashboard** com os alunos classificados por nível de risco:

| Nível | Probabilidade |
|-------|---------------|
| 🔴 ALTO | 70% ou mais |
| 🟠 MÉDIO | de 40% a 69% |
| 🟢 BAIXO | menos de 40% |

---

## 🛠️ Tecnologias

| Camada | Tecnologia | Função |
|--------|-----------|--------|
| Banco de dados | PostgreSQL | Guarda os dados dos alunos |
| Machine Learning | Python, pandas, scikit-learn | Treina o modelo |
| API do modelo | FastAPI | Entrega a previsão |
| Back-end | Java 17 + Spring Boot | Regras de negócio e comunicação |
| Front-end | React + Vite + Recharts | Dashboard com gráfico e tabela |

---

## 🧩 Como as partes se conectam

```
[React]  →  [Java Spring Boot]  →  [PostgreSQL]
 (tela)          (back-end)         (dados)
                     ↓
               [Python FastAPI]
              (modelo de previsão)
```

---

## 📁 Estrutura de pastas

```
evasao/
├── database/
│   └── schema.sql          # cria a tabela de alunos
├── ml/
│   ├── gerar_dados.py      # gera dados fictícios
│   ├── treinar.py          # treina e salva o modelo
│   └── api_modelo.py       # API que devolve a previsão
├── backend/                # projeto Spring Boot
└── frontend/               # projeto React
```

---

## ✅ Pré-requisitos

- Python 3.10+
- Java 17+ e Maven
- Node.js 18+
- PostgreSQL

---

## 🚀 Como executar

### 1. Banco de dados
```sql
CREATE DATABASE evasao;
```
Depois, execute o arquivo `database/schema.sql` dentro do banco criado.

### 2. Machine Learning
```bash
cd ml
pip install pandas scikit-learn sqlalchemy psycopg2-binary joblib fastapi uvicorn numpy

python gerar_dados.py     # insere 1.000 alunos fictícios
python treinar.py         # treina o modelo e cria o modelo_evasao.pkl
uvicorn api_modelo:app --port 8000
```
Teste em: http://localhost:8000/docs

### 3. Back-end
```bash
cd backend
mvn spring-boot:run
```
Teste em: http://localhost:8080/api/riscos

### 4. Front-end
```bash
cd frontend
npm install
npm run dev
```
Acesse: http://localhost:5173

> 💡 Lembre-se de trocar `SUA_SENHA` pela senha do seu PostgreSQL nos arquivos `gerar_dados.py`, `treinar.py` e `application.properties`.

---

## 🔌 Endpoints do back-end

| Método | Rota | O que faz |
|--------|------|-----------|
| GET | `/api/alunos` | Lista todos os alunos |
| POST | `/api/alunos` | Cadastra um aluno |
| GET | `/api/riscos` | Lista alunos atuais com probabilidade e nível de risco |

---

## 🤖 Sobre o modelo

- **Algoritmo:** Random Forest (200 árvores de decisão votando juntas)
- **Tipo de problema:** classificação (evadiu / não evadiu)
- **Dados:** tabulares, "foto" do aluno em um único momento (não temporais)
- **Características usadas:** idade, % de faltas, média de notas, reprovações, renda familiar, se trabalha, distância da escola e participação em atividades
- **Métrica principal:** *recall*, pois é pior deixar passar um aluno em risco do que alertar um a mais

---

## ⚖️ Ética e LGPD

- O sistema serve para **acolher e apoiar** o aluno, nunca para punir ou rotular.
- Dados de menores são sensíveis: **anonimize** nomes e restrinja o acesso.
- Evite usar informações que só existem depois da evasão (vazamento de dados).
- A previsão é uma **probabilidade**, não uma certeza. A decisão final é sempre humana.

---

## 🔭 Próximos passos

- [ ] Usar dados reais (escola, secretaria, Censo Escolar/INEP)
- [ ] Adicionar dados temporais (notas e faltas por bimestre e tendência)
- [ ] Testar outros modelos (XGBoost, Regressão Logística)
- [ ] Explicar as previsões com SHAP
- [ ] Criar formulário de cadastro no React
- [ ] Retreinar o modelo periodicamente

---

## 👤 Autor

**Seu Nome**
Curso / Instituição: _preencha aqui_
Contato: _seu e-mail ou LinkedIn_

---

## 📄 Licença

Projeto acadêmico, de uso livre para estudo.
