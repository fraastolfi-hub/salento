"""Porta i profili delle destinazioni da dati/marine.json dentro index.html.

Uso, da qualunque cartella:  python3 -I _generatore/quiz.py
Poi, se serve la home alternativa:  python3 -I _generatore/home_zi_cosimo.py  e  python3 -I _generatore/menu.py

Il blocco riscritto sta tra i commenti /*marine:inizio*/ e /*marine:fine*/ dentro CERVELLO.
Le strutture (demo) restano com'erano: le tocca demo.py.
"""
import json, os, re, sys

qui = os.path.dirname(os.path.abspath(__file__))
radice = os.path.dirname(qui)
src = os.path.join(radice, "dati", "marine.json")
dst = os.path.join(radice, "index.html")

dati = json.load(open(src, encoding="utf-8"))
marine = dati["marine"]

# controlli minimi: id unici, pagina esistente, campi completi, vicine valide
ids = [m["id"] for m in marine]
assert len(ids) == len(set(ids)), "id doppi in marine.json"
campi = ["id", "nome", "comune", "tipo", "costa", "spiaggia", "fondale", "mare", "folla", "sera", "quiete", "tuffi", "cultura", "prezzo", "cane", "piedi", "base", "plus", "contro", "consiglio", "vicine"]
for m in marine:
    for k in campi:
        assert k in m, f"{m['id']}: manca {k}"
    assert m["tipo"] in ("marina", "paese", "citta"), m["id"]
    assert m["costa"] in ("ionica", "adriatica", "punta", "entroterra"), m["id"]
    assert m["spiaggia"] in ("sabbia", "mista", "scogli", "nessuna"), m["id"]
    assert m["fondale"] in ("basso", "medio", "profondo", None), m["id"]
    assert (m["tipo"] == "marina") == (m["mare"] == 0) or m["id"] == "otranto", f"{m['id']}: tipo e mare non tornano"
    for k in ("sera", "quiete", "tuffi", "cultura"):
        assert 0 <= m[k] <= 3, f"{m['id']}: {k}"
    assert 1 <= m["prezzo"] <= 3, m["id"]
    assert set(m["folla"]) == {"giu", "lug", "ago", "set"} and all(1 <= v <= 3 for v in m["folla"].values()), m["id"]
    for v in m["vicine"]:
        assert v in ids, f"{m['id']}: vicina sconosciuta {v}"
    assert os.path.isdir(os.path.join(radice, "salento", m["id"])), f"{m['id']}: manca la pagina salento/{m['id']}/"

# quanti alloggi veri ci sono per destinazione (da dati/alloggi.json, i 1.312 di salento.it)
alloggi = json.load(open(os.path.join(radice, "dati", "alloggi.json"), encoding="utf-8"))
HOTEL = {"Hotel", "B&B", "Masseria", "Agriturismo", "Camping"}
CASE = {"Villa", "Casa o appartamento", "Trullo", "Residence"}
ALIAS = {
    "maldive-del-salento": ["Maldive del Salento", "Pescoluse"], "torre-dellorso": ["Torre dell’Orso", "Torre dell'Orso"],
    "santandrea": ["Sant’Andrea"], "marina-di-mancaversa": ["Mancaversa"], "marina-di-marittima": ["Marittima"],
    "marina-di-alliste": ["Alliste"], "nardo": ["Nardò", "Santa Maria al Bagno", "Sant’Isidoro", "Santa Caterina di Nardò", "Porto Selvaggio"],
    "patu": ["Patù", "San Gregorio"], "grecia-salentina": ["Sternatia, Lecce", "Carpignano Salentino, Lecce"],
    "tricase": ["Tricase", "Novaglie"], "lecce": ["Lecce", "San Cataldo"], "otranto": ["Otranto", "Porto Badisco", "Frassanito"],
    "san-foca": ["San Foca", "Roca Vecchia", "Melendugno, Lecce"],
}
for m in marine:
    nomi = set(ALIAS.get(m["id"], [m["nome"]]))
    h = sum(1 for x in alloggi if x["l"] in nomi and x["t"] in HOTEL)
    c = sum(1 for x in alloggi if x["l"] in nomi and x["t"] in CASE)
    m["alloggi"] = {"hotel": h, "case": c}

def js(o):
    return json.dumps(o, ensure_ascii=False, separators=(",", ":"))

righe = ",\n    ".join(js(m) for m in marine)
blocco = ("/*marine:inizio*/ /* generato da _generatore/quiz.py a partire da dati/marine.json: non modificare qui */\n"
          f"  marine: [\n    {righe}\n  ],\n"
          f"  venti: {js(dati['venti'])},\n"
          "  /*marine:fine*/")

h = open(dst, encoding="utf-8").read()
if "/*marine:inizio*/" in h:
    h2 = re.sub(r"/\*marine:inizio\*/.*?/\*marine:fine\*/", lambda _: blocco, h, count=1, flags=re.S)
else:
    # prima volta: sostituisce il vecchio blocco marine + venti dentro CERVELLO
    a = h.index("const CERVELLO = {")
    b = h.index("/* STRUTTURE (DEMO)", a)
    inizio = h.index("\n", a) + 1
    h2 = h[:inizio] + "  " + blocco + "\n  " + h[b:]
assert h2 != h or "/*marine:inizio*/" in h, "non ho trovato dove scrivere"
open(dst, "w", encoding="utf-8").write(h2)
# tabella dei profili dentro QUIZ.md, tra i marcatori
spec = os.path.join(radice, "QUIZ.md")
if os.path.exists(spec):
    t = open(spec, encoding="utf-8").read()
    F = lambda m: "".join(str(m["folla"][k]) for k in ("giu", "lug", "ago", "set"))
    righe = ["| Destinazione | Tipo | Costa | Spiaggia | Fondale | Mare (min) | Folla giu·lug·ago·set | Sera | Quiete | Tuffi | Cultura | Prezzo | Cane | A piedi | Base | Hotel + case |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for m in marine:
        righe.append(f"| [{m['nome']}](salento/{m['id']}/) | {m['tipo']} | {m['costa']} | {m['spiaggia']} | {m['fondale'] or '-'} | {m['mare']} | {' · '.join(F(m))} | {m['sera']} | {m['quiete']} | {m['tuffi']} | {m['cultura']} | {m['prezzo']} | {'sì' if m['cane'] else 'no'} | {'sì' if m['piedi'] else 'no'} | {'sì' if m['base'] else 'no'} | {m['alloggi']['hotel']} + {m['alloggi']['case']} |")
    righe.append("")
    righe.append("Per ogni destinazione i tre testi (il punto di forza, il contro, il consiglio di chi ci vive) sono in `dati/marine.json`.")
    tab = "<!-- profili:inizio (generato da _generatore/quiz.py) -->\n" + "\n".join(righe) + "\n<!-- profili:fine -->"
    t2 = re.sub(r"<!-- profili:inizio.*?<!-- profili:fine -->", lambda _: tab, t, count=1, flags=re.S)
    open(spec, "w", encoding="utf-8").write(t2)
    print("QUIZ.md: tabella dei profili aggiornata")
print(f"index.html: {len(marine)} destinazioni nel CERVELLO; alloggi contati: " + ", ".join(f"{m['id']} {m['alloggi']['hotel']}+{m['alloggi']['case']}" for m in marine))
