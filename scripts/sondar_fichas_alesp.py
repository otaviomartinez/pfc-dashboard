"""Sonda (só diagnóstico, NÃO grava nada): ficha oficial (sala, andar,
telefone, e-mail, base) de deputados da ALESP pelo XML de dados abertos, e o
total estadual 2026 de alguns números no arquivo do TSE.
Roda pela "Sonda Fiscal" com alvo=fichas_alesp.
"""
import unicodedata
import xml.etree.ElementTree as ET

import requests

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/126 Safari/537.36"}
NOMES = ["Valdomiro Lopes", "Monica Seixas", "Danilo Balas", "Rodrigo Moraes", "Rogério Nogueira",
         "Capitão Telhada", "Itamar Borges", "Professora Bebel", "Maria Lúcia Amary", "Caio França",
         "Vitão do Cachorrão", "Ricardo Madalena", "Beth Sahão", "Edson Giriboni"]


def n(s):
    s = unicodedata.normalize("NFKD", str(s or ""))
    return " ".join("".join(c for c in s if not unicodedata.combining(c)).lower().split())


x = requests.get("https://www.al.sp.gov.br/repositorioDados/deputados/deputados.xml", headers=UA, timeout=90)
print("XML", x.status_code, len(x.content))
for dep in ET.fromstring(x.content).iter("Deputado"):
    f = {c.tag: (c.text or "").strip() for c in dep if len(c) == 0}
    nome = f.get("NomeParlamentar", "")
    if any(n(a) in n(nome) for a in NOMES):
        print("FICHA|" + "|".join(f"{k}={' '.join(f.get(k, '').split())[:140]}" for k in
              ("NomeParlamentar", "Partido", "Situacao", "Sala", "Andar", "Telefone", "Email", "txtBaseEleitoral")))

j = requests.get("https://resultados.tse.jus.br/oficial/ele2026/6259/dados/sp/sp-c0007-e006259-u.json",
                 headers=UA, timeout=90).json()
achados = []


def varre(no):
    if isinstance(no, dict):
        if "vap" in no and len(str(no.get("n", ""))) == 5:
            nm = no.get("nmu") or no.get("nm") or ""
            if any(k in n(nm) for k in ("vitao", "amary", "bebel", "itamar", "caio franca", "madalena",
                                        "sahao", "giriboni")):
                achados.append(no)
        for v in no.values():
            varre(v)
    elif isinstance(no, list):
        for v in no:
            varre(v)


varre(j)
for a in achados:
    print("TSE|" + "|".join(f"{k}={a.get(k)}" for k in ("n", "nmu", "nm", "vap", "st", "dvt", "e", "seq")))
