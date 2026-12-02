"""Sonda (só diagnóstico, NÃO grava nada): de quais deputados da lista de
prospecção o PFC JÁ ganhou emenda, segundo o CRM (abas 'Deputados' e
'Prospecção') e os dados públicos de emendas.

O REPOSITÓRIO É PÚBLICO e este log também: imprime SÓ, para os nomes da lista,
sinais sim/não. Nunca imprime Diálogo, valor, observação, contato ou nome de
quem não está na lista (regra 2 do CLAUDE.md).
Roda pela "Sonda Fiscal" com alvo=emendas_ganhas.
"""
import json
import os
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

LISTA = ["Danilo Balas", "Rogério Nogueira", "Maria Lúcia Amary", "Vitão do Cachorrão",
         "Capitão Telhada", "Professora Bebel", "Itamar Borges", "Valdomiro Lopes",
         "Rodrigo Moraes", "Monica Seixas", "Caio França", "Ricardo Madalena", "Beth Sahão"]


def n(s):
    s = unicodedata.normalize("NFKD", str(s or ""))
    return " ".join("".join(c for c in s if not unicodedata.combining(c)).lower().split())


def quem(texto):
    t = n(texto)
    return [a for a in LISTA if n(a) in t or n(a).split()[-1] in t.split() and n(a).split()[0] in t.split()]


sinais = {a: [] for a in LISTA}

# ------------------------------------------------------------------ CRM
js, key = os.environ.get("GCP_SERVICE_ACCOUNT_JSON"), os.environ.get("SPREADSHEET_KEY")
if js and key:
    import gspread
    from google.oauth2.service_account import Credentials
    cli = gspread.authorize(Credentials.from_service_account_info(
        json.loads(js), scopes=["https://www.googleapis.com/auth/spreadsheets.readonly"]))
    sh = cli.open_by_key(key)
    abas = [w.title for w in sh.worksheets()]
    print("CRM: conectado")
    if "Deputados" in abas:
        for r in sh.worksheet("Deputados").get_all_records():
            for a in quem(r.get("Deputado", "")):
                st = n(r.get("Status", ""))
                if "aprovad" in st:
                    sinais[a].append("CRM: etapa Emenda aprovada")
                elif "encaminh" in st or "empenh" in st or "protocol" in st:
                    sinais[a].append("CRM: etapa Emenda encaminhada")
                if str(r.get("Emenda/Ação", "")).strip():
                    sinais[a].append("CRM: campo Emenda/Ação preenchido")
                if not sinais[a]:
                    sinais[a].append("CRM: no CRM, sem emenda registrada")
    if "Prospecção" in abas:
        for r in sh.worksheet("Prospecção").get_all_records():
            if "emenda" not in n(r.get("Tipo", "")):
                continue
            for a in quem(f'{r.get("Nome", "")} {r.get("Financiador", "")}'):
                sinais[a].append(f'Prospecção: emenda com status "{str(r.get("Status", "")).strip()}"')
else:
    print("CRM: sem credencial neste passo")

# ------------------------------------------------------------------ dado público
try:
    from src import emendas
    chaves = ("ufscar", "futuro cientista", "universidade federal de sao carlos",
              "fundacao de apoio institucional", "fai ufscar", "fai-ufscar")
    for ano in (2023, 2024, 2025):
        for l in emendas.linhas_da_api(ano):
            if any(k in n(l["objeto"]) for k in chaves):
                print(f'PUBLICO|{ano}|{l["parlamentar"]}|{l["municipio"]}|{l["estagio"]}|{l["valor"]:.0f}|{l["objeto"][:160]}')
except Exception as e:  # noqa: BLE001
    print("PUBLICO: falhou", type(e).__name__, str(e)[:150])

print()
for a, s in sinais.items():
    print(f"GANHO|{a}|{'; '.join(dict.fromkeys(s)) or 'não está no CRM'}")
