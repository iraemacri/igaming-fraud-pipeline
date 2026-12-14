# iGaming Fraud & Affiliate Analytics Pipeline

Pipeline de dados moderna para **detecção de fraude** e **performance de afiliados** em uma plataforma digital (iGaming), com **Medallion Architecture** (Bronze → Silver → Gold) orquestrada em **Airflow**, transformações em **dbt** sobre **BigQuery**, e dashboard analítico em **Power BI** — **do dado cru ao sinal de fraude pronto para o gestor**.

> **Sobre este repositório:** projeto de portfólio derivado de um case técnico de engenharia de dados. Os dados são **100% sintéticos** (IDs fictícios, IPs de faixa privada, e-mails fake) e nenhum material proprietário de terceiros está incluído. O objetivo é demonstrar arquitetura, modelagem e decisões técnicas.

## Entregáveis

| Entregável | Onde |
|---|---|
| Arquitetura Medallion (diagrama + camadas) | [`arquitetura/01_arquitetura_medallion.md`](arquitetura/01_arquitetura_medallion.md) |
| Definição de cargas (full vs incremental) | [`arquitetura/02_definicao_cargas.md`](arquitetura/02_definicao_cargas.md) |
| DAG de orquestração | [`airflow/dags/dag_ingestao_igaming.py`](airflow/dags/) |
| Modelos dbt (staging / silver / gold) | [`dbt/models/`](dbt/models/) |
| Dashboard (Fraud / Affiliates / Financial) | [`dashboard/03_dashboard_powerbi.md`](dashboard/03_dashboard_powerbi.md) |
| Profiling das fontes | [`PROFILING.md`](PROFILING.md) |

---

## 1. Problema e escopo

Uma plataforma digital recebe dados heterogêneos (JSON e CSV) de quatro fontes — cadastro de jogadores, sessões de acesso, transações financeiras e aquisição por afiliados. Esses dados precisam ser ingeridos, tratados e estruturados em camadas analíticas que permitam **identificar padrões suspeitos** e **medir performance de aquisição**.

**Fontes e volumes (dados sintéticos):**

| Fonte | Formato | Registros | Chave |
|---|---|---|---|
| `players` | JSON | 600 | `player_id` |
| `sessions` | JSON | 4.000 | `session_id` |
| `transactions` | CSV | 1.800 | `transaction_id` |
| `affiliate_cpa_ftd` | CSV | 2.000 | `affiliate_id` + `player_id` (50 afiliados) |

---

## 2. Principais resultados

**Financeiro (transações):**

| Tipo | Qtd | Volume |
|---|---|---|
| Depósitos | 591 | $898.036,88 |
| Saques | 637 | $967.211,48 |
| Apostas | 572 | $849.419,55 |

**Sinais de fraude detectados na camada Gold:**

- **150 jogadores depositaram e nunca apostaram** — padrão clássico de abuso de bônus / lavagem.
- **IP compartilhado** entre contas distintas (ex.: um IP usado por 2 players diferentes) — possível multi-accounting.
- **Device sharing** — mesmo dispositivo associado a múltiplos jogadores.
- **Anomalias de afiliados** — 344 linhas com `ftd > registrations`, 139 com `registrations > clicks` e 63 com `ftd > 0` sem nenhum registro: inconsistências típicas de fraude de aquisição.

> **Transparência:** por serem dados sintéticos, os números acima são ilustrativos e servem para validar a lógica de detecção, não como medição de um ambiente real.

---

## 3. Arquitetura

```
Fontes (JSON/CSV)
      │
      ▼
Airflow  ──  DAG dag_ingestao_igaming (ingestão → transformação → modelos)
      │
      ▼
BRONZE (igaming_bronze)   Dados crus, schema da fonte, coluna _ingested_at, particionado por data
      │
      ▼
SILVER (igaming_silver)   Deduplicação, normalização (e-mail lowercase), tipagem, integridade, joins
      │                    dim_players · dim_sessions · dim_affiliates · fct_transactions
      ▼
GOLD (igaming_gold)       Métricas e sinais prontos para consumo
      │                    fct_fraud_signals · fct_affiliate_performance · fct_financial_summary
      ▼
Power BI                  Fraud Overview · Affiliate Metrics · Financial Signals
```

| Camada | Propósito | Conteúdo |
|---|---|---|
| **Bronze** | Preservar a fonte como chegou | Sem transformação; `_ingested_at` para rastreio; particionado por data |
| **Silver** | Dados limpos e conformados | Dedup por PK, normalização, integridade referencial, colunas derivadas |
| **Gold** | Métricas de negócio | Sinais de fraude, performance de afiliados, resumo financeiro (GGR/LTV) |

Detalhes em [`arquitetura/01_arquitetura_medallion.md`](arquitetura/01_arquitetura_medallion.md).

---

## 4. Definição de cargas

| Dataset | Frequência | Tipo | Justificativa |
|---|---|---|---|
| `players` | Diária | **Full** | Cadastro muda pouco; volume pequeno; full garante consistência e simplifica a lógica |
| `sessions` | Horária | **Incremental** | Alto volume; detecção de fraude exige dados recentes; controle por `timestamp` |
| `transactions` | Horária | **Incremental** | Movimentações críticas e append-only; captura rápida de depósitos/saques |
| `affiliate_cpa_ftd` | Diária | **Incremental** | Avaliação diária; FTDs podem ser atualizados; upsert por chave composta |

Controle incremental via `timestamp` e `_ingested_at`; justificativas completas em [`arquitetura/02_definicao_cargas.md`](arquitetura/02_definicao_cargas.md).

---

## 5. Sinais de fraude (camada Gold)

O case pedia **pelo menos 2**; foram implementados **4**:

1. **Multi-accounting** — mesmo IP usado por múltiplas contas.
2. **Deposit without bet** — depósito sem nenhuma aposta associada.
3. **Device sharing** — mesmo dispositivo em muitos jogadores.
4. **Rapid deposit → withdraw** — depósito e saque em janela curta.

Materializados em `dbt/models/gold/fct_fraud_signals.sql`.

---

## 6. Observabilidade

| Ponto | Métrica | Ação |
|---|---|---|
| Ingestão | Volume de registros | Alerta se < 90% do esperado |
| Schema | Mudança de estrutura | Alerta imediato |
| Qualidade | % de registros válidos | Alerta se < 95% |
| Latência | Fonte → Gold | SLA no dashboard |
| Fraude | Nº de sinais detectados | Monitoramento contínuo |

---

## 7. Estrutura do repositório

```
.
├── arquitetura/
│   ├── 01_arquitetura_medallion.md      # Diagrama e descrição das camadas
│   └── 02_definicao_cargas.md           # Frequência, full vs incremental, justificativas
├── airflow/
│   └── dags/dag_ingestao_igaming.py     # Orquestração: ingestão → transformação → modelos
├── dbt/
│   ├── dbt_project.yml
│   └── models/
│       ├── staging/                     # Bronze: ingestão crua (stg_*)
│       ├── silver/                      # Limpeza e conformação (dim_*, fct_*)
│       └── gold/                        # Métricas e sinais (fct_*)
├── scripts/
│   ├── profile_data.py                  # Profiling das fontes
│   ├── load_bronze.py                   # Carga Bronze
│   └── check_bq_auth.py                 # Checagem de acesso ao BigQuery
├── dashboard/03_dashboard_powerbi.md    # Documentação do dashboard
├── BASES_CASE/                          # Dados sintéticos de exemplo
├── PROFILING.md                         # Relatório de profiling
├── .env.example                         # Template (o .env real não é versionado)
└── .gitignore
```

---

## 8. Como rodar

**Pré-requisitos:** Python 3.11+, Airflow, dbt-bigquery, uma conta GCP com BigQuery habilitado.

```bash
# 1. Ambiente
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. Configuração (NÃO versione credenciais)
cp .env.example .env            # preencha project_id e caminho da service account
python scripts/check_bq_auth.py # valida acesso ao BigQuery

# 3. Carga Bronze
python scripts/load_bronze.py

# 4. Transformações
cd dbt && dbt deps && dbt build # roda models + testes (staging → silver → gold)
```

> A chave de service account do GCP e o `.env` **não são versionados** (ver `.gitignore`).

---

## 9. Decisões técnicas

- **Medallion (Bronze/Silver/Gold):** separa responsabilidades — rastreabilidade na Bronze, qualidade na Silver, negócio na Gold —, facilitando reprocessamento e auditoria.
- **Incremental onde importa:** sessions e transactions carregam só o delta por `timestamp`, reduzindo custo e latência; players usa full por ser pequeno e mutável.
- **Testes dbt:** chaves únicas, not-null e integridade referencial declarados em `schema.yml` por camada.
- **Segurança / LGPD:** e-mails normalizados e tratáveis para anonimização; nenhuma credencial no versionamento; dados do repositório são sintéticos.

---

## 10. Validações (Data Quality)

| Checagem | Resultado |
|---|---|
| Nulos nas chaves primárias | 0% em todas as fontes |
| Duplicidade de PK | 0 duplicados |
| Integridade `player_id` (sessions/transactions → players) | validada na Silver |
| Normalização de e-mail | 22% vinham com maiúsculas → padronizados para lowercase |

---

## 11. Evolução para produção

- Orquestração gerenciada (Cloud Composer / Astronomer) com SLAs e alertas.
- Testes de qualidade como gate de deploy (dbt test em CI/CD).
- Camada de métricas incremental (`dbt` incremental models) na Gold para volumes maiores.
- Catálogo de dados e lineage (dbt docs) publicado.
- Monitoramento de deriva de schema e de distribuição dos sinais de fraude.

---

## Stack

`Apache Airflow` · `dbt` · `Google BigQuery` · `Power BI` · `SQL` · `Python`

## Autor

**Iraê Szabo Macri** — Engenheiro / Analista de Dados · [irae.macri@gmail.com](mailto:irae.macri@gmail.com)
