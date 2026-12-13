# Previsão de Evasão Escolar

Sistema que prevê quais alunos têm maior risco de abandonar o curso e mostra o resultado em um dashboard simples, com semáforo e o principal motivo do alerta.

O modelo usa o histórico de 6 meses de cada aluno (frequência, notas, atraso na mensalidade e acessos à plataforma). Além da média, ele analisa a **tendência** de cada indicador, ou seja, se está melhorando ou piorando mês a mês.

## Como funciona

| Camada | Tecnologia | O que faz |
|---|---|---|
| Banco de dados | SQLite (`evasao.db`) | Guarda alunos, histórico mensal e previsões |
| Machine Learning | Python, pandas, scikit-learn | Gera 500 alunos simulados, treina o modelo e grava o risco de cada um |
| Backend | Java (`HttpServer` nativo + SQLite JDBC) | Lê o banco e entrega os dados em JSON |
| Frontend | HTML, CSS e JavaScript | Dashboard com 🔴 risco alto, 🟡 atenção e 🟢 tranquilo |

## Estrutura do projeto

```
projeto_evasao/
├── treinar.py      # cria o banco, gera dados, treina o modelo
├── Servidor.java   # backend
├── index.html      # dashboard
└── evasao.db       # banco de dados (gerado pelo treinar.py)
```

## Como rodar

### 1. Requisitos
- Python 3.9 ou mais novo
- Java 17 ou mais novo (JDK)
- Bibliotecas Python: `pip install pandas numpy scikit-learn`
- Driver do SQLite para Java: baixe o arquivo `sqlite-jdbc-3.54.1.0.jar` na página de [releases do sqlite-jdbc](https://github.com/xerial/sqlite-jdbc/releases) e coloque na pasta do projeto (o `.jar` não está incluído neste repositório)

### 2. Gerar os dados e treinar o modelo
```
python treinar.py
```
O comando cria o `evasao.db` e mostra o relatório de desempenho do modelo.

### 3. Ligar o servidor
```
java -cp sqlite-jdbc-3.54.1.0.jar Servidor.java
```
Os avisos `WARNING` que aparecem no terminal são normais e não afetam o funcionamento.

### 4. Abrir o dashboard
Acesse **http://localhost:8080** no navegador.

- Clique em um cartão colorido para filtrar os alunos por nível de risco.
- Clique em um aluno para ver a evolução da frequência dele mês a mês.

## Sobre o modelo

- **Algoritmo:** Gradient Boosting (`GradientBoostingClassifier`)
- **Dados:** 500 alunos simulados, 80% para treino e 20% para teste
- **Variáveis:** média e tendência de frequência, notas, atraso na mensalidade e acessos, mais se o aluno trabalha

### Resultado no teste (100 alunos que o modelo não viu)

| Classe | Precision | Recall |
|---|---|---|
| Permanece | 0,86 | 0,80 |
| Evade | 0,59 | 0,69 |

Acerto geral de **77%**. O modelo identifica cerca de 7 em cada 10 alunos que realmente evadiriam. O sinal mais importante é a **frequência caindo mês a mês**, com cerca de 62% do peso da decisão.

## Limitações

- Os dados são **simulados**, então o modelo descobre padrões criados pelo próprio gerador. Para uso real, basta trocar a geração de dados do `treinar.py` por dados reais da instituição.
- O dashboard mostra o risco de todos os 500 alunos, incluindo os usados no treino. O número confiável de desempenho é o do relatório de teste.
- Parte dos alertas é falso alarme (precision de 0,59 para evasão), o que é aceitável em um sistema de prevenção.
