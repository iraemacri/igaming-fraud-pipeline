"""
Script de Profiling dos Dados
Lê os 4 arquivos de BASES_CASE/ e gera PROFILING.md com análise completa.
Trata JSON como array OU json lines.
"""

import json
import csv
import os
from datetime import datetime
from pathlib import Path
from collections import Counter

BASE_DIR = Path(__file__).resolve().parent.parent / "BASES_CASE"
OUTPUT_FILE = Path(__file__).resolve().parent.parent / "PROFILING.md"


def load_json(path):
    """Carrega JSON — trata array e json lines."""
    with open(path, "r", encoding="utf-8") as f:
        content = f.read().strip()
    # Tentar array
    try:
        data = json.loads(content)
        if isinstance(data, list):
            return data
    except json.JSONDecodeError:
        pass
    # Tentar json lines
    data = []
    for line in content.splitlines():
        line = line.strip()
        if line:
            data.append(json.loads(line))
    return data


def load_csv(path):
    """Carrega CSV."""
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader), reader.fieldnames


def infer_type(value):
    """Infere tipo de um valor."""
    if value is None or value == "":
        return "null"
    if isinstance(value, (int, float)):
        return "number"
    # Tentar int
    try:
        int(value)
        return "int"
    except (ValueError, TypeError):
        pass
    # Tentar float
    try:
        float(value)
        return "float"
    except (ValueError, TypeError):
        pass
    # Tentar data
    for fmt in ["%Y-%m-%d", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"]:
        try:
            datetime.strptime(value, fmt)
            return "datetime"
        except ValueError:
            pass
    return "string"


def profile_data(rows, columns, name):
    """Gera profiling para um dataset."""
    result = []
    result.append(f"## {name}\n")

    # Geral
    result.append(f"- **Total de registros:** {len(rows)}")
    result.append(f"- **Colunas:** {len(columns)}")
    result.append(f"- **Nomes das colunas:** {', '.join(columns)}\n")

    # Tipos inferidos
    result.append("### Tipos Inferidos\n")
    result.append("| Coluna | Tipo Inferido |")
    result.append("|--------|---------------|")
    for col in columns:
        types = Counter()
        for row in rows[:100]:  # Amostra
            types[infer_type(row.get(col))] += 1
        most_common = types.most_common(1)[0][0]
        result.append(f"| {col} | {most_common} |")
    result.append("")

    # Nulos por coluna
    result.append("### Nulos por Coluna\n")
    result.append("| Coluna | Qtd Nulos | % Nulos |")
    result.append("|--------|-----------|---------|")
    for col in columns:
        nulls = sum(1 for row in rows if not row.get(col) or row.get(col).strip() == "")
        pct = (nulls / len(rows) * 100) if len(rows) > 0 else 0
        result.append(f"| {col} | {nulls} | {pct:.1f}% |")
    result.append("")

    return result


def profile_players(rows):
    """Profiling específico de players.json."""
    result = []

    # Min/Max created_at
    dates = [r.get("created_at", "") for r in rows if r.get("created_at")]
    dates.sort()
    result.append("### Datas\n")
    result.append(f"- **created_at min:** {dates[0] if dates else 'N/A'}")
    result.append(f"- **created_at max:** {dates[-1] if dates else 'N/A'}\n")

    # Chaves
    player_ids = [r.get("player_id", "") for r in rows]
    result.append("### Chaves\n")
    result.append(f"- **player_id distintos:** {len(set(player_ids))}")
    result.append(f"- **player_id duplicados:** {len(player_ids) - len(set(player_ids))}\n")

    # Emails com maiúscula
    upper_emails = sum(1 for r in rows if r.get("email", "") != r.get("email", "").lower())
    result.append("### Normalização de Emails\n")
    result.append(f"- **Emails com letra maiúscula:** {upper_emails}")
    result.append(f"- **Percentual:** {upper_emails / len(rows) * 100:.1f}%\n")

    return result


def profile_sessions(rows):
    """Profiling específico de sessions.json."""
    result = []

    # Timestamps
    timestamps = [r.get("timestamp", "") for r in rows if r.get("timestamp")]
    timestamps.sort()
    result.append("### Timestamps\n")
    result.append(f"- **timestamp min:** {timestamps[0] if timestamps else 'N/A'}")
    result.append(f"- **timestamp max:** {timestamps[-1] if timestamps else 'N/A'}\n")

    # Chaves
    session_ids = [r.get("session_id", "") for r in rows]
    player_ids = [r.get("player_id", "") for r in rows]
    result.append("### Chaves\n")
    result.append(f"- **session_id distintos:** {len(set(session_ids))}")
    result.append(f"- **session_id duplicados:** {len(session_ids) - len(set(session_ids))}")
    result.append(f"- **player_id distintos:** {len(set(player_ids))}\n")

    # IPs usados por mais de 1 player
    ip_players = {}
    for r in rows:
        ip = r.get("ip", "")
        pid = r.get("player_id", "")
        if ip not in ip_players:
            ip_players[ip] = set()
        ip_players[ip].add(pid)
    ips_multi = {ip: players for ip, players in ip_players.items() if len(players) > 1}
    result.append("### Análise de IPs\n")
    result.append(f"- **IPs distintos:** {len(ip_players)}")
    result.append(f"- **IPs usados por mais de 1 player:** {len(ips_multi)}")
    if ips_multi:
        result.append("\n| IP | Nº Players | Players |")
        result.append("|-----|------------|---------|")
        for ip, players in sorted(ips_multi.items(), key=lambda x: -len(x[1]))[:10]:
            result.append(f"| {ip} | {len(players)} | {', '.join(sorted(players)[:5])}{'...' if len(players) > 5 else ''} |")
    result.append("")

    # Players por device
    device_players = {}
    for r in rows:
        device = r.get("device", "")
        pid = r.get("player_id", "")
        if device not in device_players:
            device_players[device] = set()
        device_players[device].add(pid)
    result.append("### Players por Device\n")
    result.append("| Device | Nº Players Distintos |")
    result.append("|--------|---------------------|")
    for device, players in sorted(device_players.items(), key=lambda x: -len(x[1])):
        result.append(f"| {device} | {len(players)} |")
    result.append("")

    return result


def profile_transactions(rows):
    """Profiling específico de transactions.csv."""
    result = []

    # Timestamps
    timestamps = [r.get("timestamp", "") for r in rows if r.get("timestamp")]
    timestamps.sort()
    result.append("### Timestamps\n")
    result.append(f"- **timestamp min:** {timestamps[0] if timestamps else 'N/A'}")
    result.append(f"- **timestamp max:** {timestamps[-1] if timestamps else 'N/A'}\n")

    # Chaves
    tx_ids = [r.get("transaction_id", "") for r in rows]
    player_ids = [r.get("player_id", "") for r in rows]
    result.append("### Chaves\n")
    result.append(f"- **transaction_id distintos:** {len(set(tx_ids))}")
    result.append(f"- **transaction_id duplicados:** {len(tx_ids) - len(set(tx_ids))}")
    result.append(f"- **player_id distintos:** {len(set(player_ids))}\n")

    # Contagem e soma por type
    type_stats = {}
    for r in rows:
        t = r.get("type", "")
        amt = float(r.get("amount", 0))
        if t not in type_stats:
            type_stats[t] = {"count": 0, "sum": 0.0}
        type_stats[t]["count"] += 1
        type_stats[t]["sum"] += amt
    result.append("### Transações por Tipo\n")
    result.append("| Tipo | Contagem | Soma Amount | Média |")
    result.append("|------|----------|-------------|-------|")
    for t, stats in sorted(type_stats.items()):
        avg = stats["sum"] / stats["count"] if stats["count"] > 0 else 0
        result.append(f"| {t} | {stats['count']} | ${stats['sum']:,.2f} | ${avg:,.2f} |")
    result.append("")

    # Players com deposit e sem bet
    player_types = {}
    for r in rows:
        pid = r.get("player_id", "")
        t = r.get("type", "")
        if pid not in player_types:
            player_types[pid] = set()
        player_types[pid].add(t)
    deposit_no_bet = [pid for pid, types in player_types.items() if "deposit" in types and "bet" not in types]
    result.append("### Alertas de Fraude\n")
    result.append(f"- **Players com deposit e SEM nenhum bet:** {len(deposit_no_bet)}")
    if deposit_no_bet:
        result.append(f"  - IDs: {', '.join(deposit_no_bet[:10])}{'...' if len(deposit_no_bet) > 10 else ''}")
    result.append("")

    return result


def profile_affiliates(rows):
    """Profiling específico de affiliate_cpa_ftd.csv."""
    result = []

    # Chaves
    aff_ids = [r.get("affiliate_id", "") for r in rows]
    player_ids = [r.get("player_id", "") for r in rows]
    result.append("### Chaves\n")
    result.append(f"- **affiliate_id distintos:** {len(set(aff_ids))}")
    result.append(f"- **player_id distintos:** {len(set(player_ids))}\n")

    # ftd > registrations
    ftd_gt_reg = sum(1 for r in rows if int(r.get("ftd", 0)) > int(r.get("registrations", 0)))
    result.append("### Validações\n")
    result.append(f"- **Linhas com ftd > registrations:** {ftd_gt_reg}")

    # registrations > clicks
    reg_gt_clicks = sum(1 for r in rows if int(r.get("registrations", 0)) > int(r.get("clicks", 0)))
    result.append(f"- **Linhas com registrations > clicks:** {reg_gt_clicks}")

    # ftd > 0 e registrations = 0
    ftd_no_reg = sum(1 for r in rows if int(r.get("ftd", 0)) > 0 and int(r.get("registrations", 0)) == 0)
    result.append(f"- **Linhas com ftd > 0 e registrations = 0:** {ftd_no_reg}")
    result.append("")

    return result


def main():
    lines = []
    lines.append("# PROFILING DOS DADOS\n")
    lines.append(f"**Gerado em:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    lines.append("---\n")

    # --- PLAYERS ---
    print("Analisando players.json...")
    players = load_json(BASE_DIR / "players.json")
    columns = list(players[0].keys()) if players else []
    lines.extend(profile_data(players, columns, "players.json"))
    lines.extend(profile_players(players))

    # --- SESSIONS ---
    print("Analisando sessions.json...")
    sessions = load_json(BASE_DIR / "sessions.json")
    columns = list(sessions[0].keys()) if sessions else []
    lines.extend(profile_data(sessions, columns, "sessions.json"))
    lines.extend(profile_sessions(sessions))

    # --- TRANSACTIONS ---
    print("Analisando transactions.csv...")
    transactions, csv_cols = load_csv(BASE_DIR / "transactions.csv")
    lines.extend(profile_data(transactions, csv_cols, "transactions.csv"))
    lines.extend(profile_transactions(transactions))

    # --- AFFILIATES ---
    print("Analisando affiliate_cpa_ftd.csv...")
    affiliates, csv_cols = load_csv(BASE_DIR / "affiliate_cpa_ftd.csv")
    lines.extend(profile_data(affiliates, csv_cols, "affiliate_cpa_ftd.csv"))
    lines.extend(profile_affiliates(affiliates))

    # --- RESUMO ---
    lines.append("---\n")
    lines.append("## Resumo Geral\n")
    lines.append("| Dataset | Registros | Colunas | Chaves Distintas |")
    lines.append("|---------|-----------|---------|------------------|")
    lines.append(f"| players.json | {len(players)} | {len(columns)} | {len(set(r.get('player_id','') for r in players))} |")
    lines.append(f"| sessions.json | {len(sessions)} | {len(columns)} | {len(set(r.get('session_id','') for r in sessions))} |")
    lines.append(f"| transactions.csv | {len(transactions)} | {len(csv_cols)} | {len(set(r.get('transaction_id','') for r in transactions))} |")
    lines.append(f"| affiliate_cpa_ftd.csv | {len(affiliates)} | {len(csv_cols)} | {len(set(r.get('affiliate_id','') for r in affiliates))} |")
    lines.append("")

    # Escrever
    OUTPUT_FILE.write_text("\n".join(lines), encoding="utf-8")
    print(f"\nPROFILING.md gerado em: {OUTPUT_FILE}")
    print("Concluído!")


if __name__ == "__main__":
    main()
