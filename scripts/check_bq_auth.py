"""
Script de validação de autenticação no BigQuery.
Usa service account keyfile para conectar e testar permissões.
NÃO cria datasets nem tabelas — apenas leitura.
"""

import os
import sys
from pathlib import Path

PROJECT = os.getenv("GCP_PROJECT_ID", "")
LOCATION = os.getenv("GCP_LOCATION", "southamerica-east1")
KEYFILE = Path(os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "./credentials/service_account.json"))


def main():
    print("=" * 60)
    print("VALIDAÇÃO DE AUTENTICAÇÃO - BIGQUERY")
    print("=" * 60)

    if not PROJECT:
        print("\nERRO: defina a variável de ambiente GCP_PROJECT_ID.")
        sys.exit(1)

    # --------------------------------------------------------
    # 1. Verificar se keyfile existe
    # --------------------------------------------------------
    print(f"\n[1] Verificando keyfile: {KEYFILE.name}")
    if not KEYFILE.exists():
        print(f"    ERRO: Keyfile não encontrado em {KEYFILE}")
        sys.exit(1)
    print(f"    OK: Keyfile encontrado ({KEYFILE.stat().st_size} bytes)")

    # --------------------------------------------------------
    # 2. Carregar credenciais
    # --------------------------------------------------------
    print("\n[2] Carregando credenciais da service account...")
    try:
        from google.oauth2.service_account import Credentials

        credentials = Credentials.from_service_account_file(
            str(KEYFILE),
            scopes=["https://www.googleapis.com/auth/cloud-platform"],
        )
        print(f"    OK: Credenciais carregadas com sucesso")
    except Exception as e:
        print(f"    ERRO ao carregar credenciais: {type(e).__name__}: {e}")
        sys.exit(1)

    # --------------------------------------------------------
    # 3. Instanciar client BigQuery
    # --------------------------------------------------------
    print(f"\n[3] Instanciando BigQuery Client...")
    print(f"    Project:  {PROJECT}")
    print(f"    Location: {LOCATION}")
    try:
        from google.cloud import bigquery

        client = bigquery.Client(
            project=PROJECT,
            credentials=credentials,
            location=LOCATION,
        )
        print(f"    OK: Client criado com sucesso")
    except Exception as e:
        print(f"    ERRO ao criar client: {type(e).__name__}: {e}")
        sys.exit(1)

    # --------------------------------------------------------
    # 4. Executar query de teste
    # --------------------------------------------------------
    print("\n[4] Executando query de teste: SELECT 1 AS ok")
    try:
        query_job = client.query("SELECT 1 AS ok")
        results = list(query_job.result())
        for row in results:
            print(f"    OK: Resultado = {row.ok}")
    except Exception as e:
        print(f"    ERRO ao executar query: {type(e).__name__}: {e}")
        print(f"    Detalhes: {e}")
        sys.exit(1)

    # --------------------------------------------------------
    # 5. Listar datasets existentes
    # --------------------------------------------------------
    print("\n[5] Listando datasets no projeto...")
    try:
        datasets = list(client.list_datasets())
        if datasets:
            print(f"    OK: {len(datasets)} dataset(s) encontrado(s):")
            for ds in datasets:
                print(f"      - {ds.dataset_id}")
        else:
            print("    OK: Nenhum dataset encontrado (vazio, mas sem erro)")
    except Exception as e:
        print(f"    ERRO ao listar datasets: {type(e).__name__}: {e}")
        print(f"    Detalhes: {e}")
        sys.exit(1)

    # --------------------------------------------------------
    # 6. Informações da credencial
    # --------------------------------------------------------
    print("\n[6] Informações da credencial:")
    print(f"    service_account_email: {credentials.service_account_email}")
    print(f"    project:               {credentials.project_id}")

    # --------------------------------------------------------
    # RESUMO
    # --------------------------------------------------------
    print("\n" + "=" * 60)
    print("TODAS AS VALIDAÇÕES PASSARAM COM SUCESSO")
    print("=" * 60)


if __name__ == "__main__":
    main()
