# PROFILING DOS DADOS

**Gerado em:** 2026-08-26 16:07:16

---

## players.json

- **Total de registros:** 600
- **Colunas:** 4
- **Nomes das colunas:** player_id, email, city, created_at

### Tipos Inferidos

| Coluna | Tipo Inferido |
|--------|---------------|
| player_id | string |
| email | string |
| city | string |
| created_at | datetime |

### Nulos por Coluna

| Coluna | Qtd Nulos | % Nulos |
|--------|-----------|---------|
| player_id | 0 | 0.0% |
| email | 0 | 0.0% |
| city | 0 | 0.0% |
| created_at | 0 | 0.0% |

### Datas

- **created_at min:** 2023-09-22
- **created_at max:** 2026-03-09

### Chaves

- **player_id distintos:** 600
- **player_id duplicados:** 0

### Normalização de Emails

- **Emails com letra maiúscula:** 132
- **Percentual:** 22.0%

## sessions.json

- **Total de registros:** 4000
- **Colunas:** 5
- **Nomes das colunas:** session_id, player_id, ip, device, timestamp

### Tipos Inferidos

| Coluna | Tipo Inferido |
|--------|---------------|
| session_id | string |
| player_id | string |
| ip | string |
| device | string |
| timestamp | string |

### Nulos por Coluna

| Coluna | Qtd Nulos | % Nulos |
|--------|-----------|---------|
| session_id | 0 | 0.0% |
| player_id | 0 | 0.0% |
| ip | 0 | 0.0% |
| device | 0 | 0.0% |
| timestamp | 0 | 0.0% |

### Timestamps

- **timestamp min:** 2025-12-31T11:19:20.821710
- **timestamp max:** 2026-03-10T21:07:20.816188

### Chaves

- **session_id distintos:** 4000
- **session_id duplicados:** 0
- **player_id distintos:** 600

### Análise de IPs

- **IPs distintos:** 3999
- **IPs usados por mais de 1 player:** 1

| IP | Nº Players | Players |
|-----|------------|---------|
| 10.45.102.97 | 2 | pl_1398, pl_1554 |

### Players por Device

| Device | Nº Players Distintos |
|--------|---------------------|
| ios | 533 |
| android | 532 |
| desktop | 529 |

## transactions.csv

- **Total de registros:** 1800
- **Colunas:** 5
- **Nomes das colunas:** transaction_id, player_id, type, amount, timestamp

### Tipos Inferidos

| Coluna | Tipo Inferido |
|--------|---------------|
| transaction_id | string |
| player_id | string |
| type | string |
| amount | float |
| timestamp | datetime |

### Nulos por Coluna

| Coluna | Qtd Nulos | % Nulos |
|--------|-----------|---------|
| transaction_id | 0 | 0.0% |
| player_id | 0 | 0.0% |
| type | 0 | 0.0% |
| amount | 0 | 0.0% |
| timestamp | 0 | 0.0% |

### Timestamps

- **timestamp min:** 2025-03-10 21:46:20
- **timestamp max:** 2026-03-10 21:46:20

### Chaves

- **transaction_id distintos:** 1800
- **transaction_id duplicados:** 0
- **player_id distintos:** 577

### Transações por Tipo

| Tipo | Contagem | Soma Amount | Média |
|------|----------|-------------|-------|
| bet | 572 | $849,419.55 | $1,485.00 |
| deposit | 591 | $898,036.88 | $1,519.52 |
| withdraw | 637 | $967,211.48 | $1,518.39 |

### Alertas de Fraude

- **Players com deposit e SEM nenhum bet:** 150
  - IDs: pl_1452, pl_1344, pl_1191, pl_1514, pl_1071, pl_1087, pl_1204, pl_1106, pl_1566, pl_1319...

## affiliate_cpa_ftd.csv

- **Total de registros:** 2000
- **Colunas:** 7
- **Nomes das colunas:** affiliate_id, player_id, country, clicks, registrations, ftd, cpa_value

### Tipos Inferidos

| Coluna | Tipo Inferido |
|--------|---------------|
| affiliate_id | string |
| player_id | string |
| country | string |
| clicks | int |
| registrations | int |
| ftd | int |
| cpa_value | int |

### Nulos por Coluna

| Coluna | Qtd Nulos | % Nulos |
|--------|-----------|---------|
| affiliate_id | 0 | 0.0% |
| player_id | 0 | 0.0% |
| country | 0 | 0.0% |
| clicks | 0 | 0.0% |
| registrations | 0 | 0.0% |
| ftd | 0 | 0.0% |
| cpa_value | 0 | 0.0% |

### Chaves

- **affiliate_id distintos:** 50
- **player_id distintos:** 581

### Validações

- **Linhas com ftd > registrations:** 344
- **Linhas com registrations > clicks:** 139
- **Linhas com ftd > 0 e registrations = 0:** 63

---

## Resumo Geral

| Dataset | Registros | Colunas | Chaves Distintas |
|---------|-----------|---------|------------------|
| players.json | 600 | 5 | 600 |
| sessions.json | 4000 | 5 | 4000 |
| transactions.csv | 1800 | 7 | 1800 |
| affiliate_cpa_ftd.csv | 2000 | 7 | 50 |
