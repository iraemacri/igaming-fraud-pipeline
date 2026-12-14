"""
Etapa 2 — Criar datasets e carregar camada Bronze no BigQuery.
Projeto: case-tecnico-grupo-otg | Location: southamerica-east1
"""

import json
import csv
import os
import sys
from pathlib import Path
from datetime import datetime, timezone

from google.oauth2.service_account import Credentials
from google.cloud import bigquery

# ============================================================
# CONFIGURACAO
# ============================================================
PROJECT = os.getenv("GCP_PROJECT_ID", "")
LOCATION = os.getenv("GCP_LOCATION", "southamerica-east1")
KEYFILE = Path(os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "./credentials/service_account.json"))
BASES = Path(__file__).resolve().parent.parent / "BASES_CASE"

DATASETS = ["igaming_bronze", "igaming_silver", "igaming_gold"]

# ============================================================
# SCHEMAS EXPLICITOS
# ============================================================
SCHEMAS = {
    "raw_players": [
        bigquery.SchemaField("player_id", "STRING"),
        bigquery.SchemaField("email", "STRING"),
        bigquery.SchemaField("city", "STRING"),
        bigquery.SchemaField("created_at", "DATE"),
        bigquery.SchemaField("_ingested_at", "TIMESTAMP"),
    ],
    "raw_sessions": [
        bigquery.SchemaField("session_id", "STRING"),
        bigquery.SchemaField("player_id", "STRING"),
        bigquery.SchemaField("ip", "STRING"),
        bigquery.SchemaField("device", "STRING"),
        bigquery.SchemaField("timestamp", "TIMESTAMP"),
        bigquery.SchemaField("_ingested_at", "TIMESTAMP"),
    ],
    "raw_transactions": [
        bigquery.SchemaField("transaction_id", "STRING"),
        bigquery.SchemaField("player_id", "STRING"),
        bigquery.SchemaField("type", "STRING"),
        bigquery.SchemaField("amount", "FLOAT64"),
        bigquery.SchemaField("timestamp", "TIMESTAMP"),
        bigquery.SchemaField("_ingested_at", "TIMESTAMP"),
    ],
    "raw_affiliates": [
        bigquery.SchemaField("affiliate_id", "STRING"),
        bigquery.SchemaField("player_id", "STRING"),
        bigquery.SchemaField("country", "STRING"),
        bigquery.SchemaField("clicks", "INT64"),
        bigquery.SchemaField("registrations", "INT64"),
        bigquery.SchemaField("ftd", "INT64"),
        bigquery.SchemaField("cpa_value", "FLOAT64"),
        bigquery.SchemaField("_ingested_at", "TIMESTAMP"),
    ],
}

# Contagens esperadas para validacao
EXPECTED_COUNTS = {
    "raw_players": 600,
    "raw_sessions": 4000,
    "raw_transactions": 1800,
    "raw_affiliates": 2000,
}


def get_client():
    """Cria client BigQuery autenticado."""
    credentials = Credentials.from_service_account_file(
        str(KEYFILE),
        scopes=["https://www.googleapis.com/auth/cloud-platform"],
    )
    return bigquery.Client(project=PROJECT, credentials=credentials, location=LOCATION)


def create_datasets(client):
    """Cria datasets de forma idempotente."""
    print("=" * 60)
    print("FASE 1: CRIANDO DATASETS")
    print("=" * 60)
    for ds_name in DATASETS:
        dataset_id = f"{PROJECT}.{ds_name}"
        dataset = bigquery.Dataset(dataset_id)
        dataset.location = LOCATION
        try:
            client.create_dataset(dataset, exists_ok=True)
            print(f"  OK: {ds_name} criado/verificado")
        except Exception as e:
            print(f"  ERRO ao criar {ds_name}: {e}")
            sys.exit(1)
    print()


def load_json_file(path):
    """Le JSON (array ou json lines) e retorna lista de dicts."""
    with open(path, "r", encoding="utf-8") as f:
        content = f.read().strip()
    try:
        data = json.loads(content)
        if isinstance(data, list):
            return data
    except json.JSONDecodeError:
        pass
    data = []
    for line in content.splitlines():
        line = line.strip()
        if line:
            data.append(json.loads(line))
    return data


def load_csv_file(path):
    """Le CSV e retorna lista de dicts."""
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)


def load_players(client):
    """Carrega players.json para raw_players."""
    print("Carregando players.json -> raw_players...")
    now = datetime.now(timezone.utc).isoformat()
    rows = load_json_file(BASES / "players.json")

    # Converter para dicts com tipos corretos
    data = []
    for r in rows:
        data.append({
            "player_id": r["player_id"],
            "email": r["email"],
            "city": r["city"],
            "created_at": r["created_at"],  # string ISO, BQ faz parse
            "_ingested_at": now,
        })

    table_id = f"{PROJECT}.igaming_bronze.raw_players"
    job_config = bigquery.LoadJobConfig(
        schema=SCHEMAS["raw_players"],
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
    )
    job = client.load_table_from_json(data, table_id, job_config=job_config)
    job.result()
    print(f"  OK: {len(data)} linhas carregadas em raw_players")


def load_sessions(client):
    """Carrega sessions.json para raw_sessions."""
    print("Carregando sessions.json -> raw_sessions...")
    now = datetime.now(timezone.utc).isoformat()
    rows = load_json_file(BASES / "sessions.json")

    data = []
    for r in rows:
        data.append({
            "session_id": r["session_id"],
            "player_id": r["player_id"],
            "ip": r["ip"],
            "device": r["device"],
            "timestamp": r["timestamp"],  # string ISO
            "_ingested_at": now,
        })

    table_id = f"{PROJECT}.igaming_bronze.raw_sessions"
    job_config = bigquery.LoadJobConfig(
        schema=SCHEMAS["raw_sessions"],
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
    )
    job = client.load_table_from_json(data, table_id, job_config=job_config)
    job.result()
    print(f"  OK: {len(data)} linhas carregadas em raw_sessions")


def load_transactions(client):
    """Carrega transactions.csv para raw_transactions."""
    print("Carregando transactions.csv -> raw_transactions...")
    now = datetime.now(timezone.utc).isoformat()
    rows = load_csv_file(BASES / "transactions.csv")

    data = []
    for r in rows:
        data.append({
            "transaction_id": r["transaction_id"],
            "player_id": r["player_id"],
            "type": r["type"],
            "amount": float(r["amount"]),
            "timestamp": r["timestamp"],  # string ISO
            "_ingested_at": now,
        })

    table_id = f"{PROJECT}.igaming_bronze.raw_transactions"
    job_config = bigquery.LoadJobConfig(
        schema=SCHEMAS["raw_transactions"],
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
    )
    job = client.load_table_from_json(data, table_id, job_config=job_config)
    job.result()
    print(f"  OK: {len(data)} linhas carregadas em raw_transactions")


def load_affiliates(client):
    """Carrega affiliate_cpa_ftd.csv para raw_affiliates."""
    print("Carregando affiliate_cpa_ftd.csv -> raw_affiliates...")
    now = datetime.now(timezone.utc).isoformat()
    rows = load_csv_file(BASES / "affiliate_cpa_ftd.csv")

    data = []
    for r in rows:
        data.append({
            "affiliate_id": r["affiliate_id"],
            "player_id": r["player_id"],
            "country": r["country"],
            "clicks": int(r["clicks"]),
            "registrations": int(r["registrations"]),
            "ftd": int(r["ftd"]),
            "cpa_value": float(r["cpa_value"]),
            "_ingested_at": now,
        })

    table_id = f"{PROJECT}.igaming_bronze.raw_affiliates"
    job_config = bigquery.LoadJobConfig(
        schema=SCHEMAS["raw_affiliates"],
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
    )
    job = client.load_table_from_json(data, table_id, job_config=job_config)
    job.result()
    print(f"  OK: {len(data)} linhas carregadas em raw_affiliates")


def validate_and_show(client):
    """Valida contagens e mostra exemplos."""
    print()
    print("=" * 60)
    print("FASE 3: VALIDACAO DE CONTAGENS E EXEMPLOS")
    print("=" * 60)

    all_ok = True
    for table_name, expected in EXPECTED_COUNTS.items():
        table_id = f"{PROJECT}.igaming_bronze.{table_name}"
        print(f"\n--- {table_name} (esperado: {expected}) ---")

        # Contagem
        result = client.query(f"SELECT COUNT(*) AS cnt FROM `{table_id}`").result()
        for row in result:
            count = row.cnt
            status = "OK" if count == expected else "FALHOU"
            if count != expected:
                all_ok = False
            print(f"  Contagem: {count} [{status}]")

        # Exemplos
        result = client.query(f"SELECT * FROM `{table_id}` LIMIT 2").result()
        print("  Exemplos:")
        for i, row in enumerate(result):
            print(f"    Row {i+1}: {dict(row)}")

    print()
    if all_ok:
        print("=" * 60)
        print("TODAS AS CONTAGENS VALIDADAS COM SUCESSO")
        print("=" * 60)
    else:
        print("=" * 60)
        print("!!! ALGUMAS CONTAGENS NAO BATERAM - VERIFICAR !!!")
        print("=" * 60)


def main():
    print("ETAPA 2 — CARREGAMENTO DA CAMADA BRONZE")
    print(f"Projeto:  {PROJECT}")
    print(f"Location: {LOCATION}")
    print(f"Keyfile:  {KEYFILE.name}")
    print()

    if not PROJECT:
        print("ERRO: defina a variável de ambiente GCP_PROJECT_ID.")
        sys.exit(1)

    client = get_client()

    # Fase 1: Criar datasets
    create_datasets(client)

    # Fase 2: Carregar dados
    print("=" * 60)
    print("FASE 2: CARREGANDO DADOS")
    print("=" * 60)
    load_players(client)
    load_sessions(client)
    load_transactions(client)
    load_affiliates(client)
    print()

    # Fase 3: Validar
    validate_and_show(client)


if __name__ == "__main__":
    main()
