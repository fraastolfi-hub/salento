import re
"""Schede hotel dai dati veri (questionario + sito ufficiale + recensioni).

Legge dati/schede/<slug>.json e scrive hotel/<slug>/index.html con lo stesso guscio
(testata, menu, footer, script) di una scheda già generata. Non tocca altro.

    python3 -I _generatore/schede_vere.py            # tutte
    python3 -I _generatore/schede_vere.py hotel-alba # una sola
"""
import json, os, re, sys, html
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"
GUSCIO = B + "hotel/hotel-picchio/index.html"
e = lambda t: html.escape(str(t), quote=True)
ICO = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.500 4.500L19 7.500"/></svg>'
ONDA = '<svg class="perche-onda" viewBox="0 0 1440 70" preserveAspectRatio="none" aria-hidden="true"><path d="M0 34c120-26 240-26 360 0s240 26 360 0 240-26 360 0 240 26 360 0v36H0z"/></svg>'
MESI = {1:"gennaio",2:"febbraio",3:"marzo",4:"aprile",5:"maggio",6:"giugno",7:"luglio",8:"agosto",9:"settembre",10:"ottobre",11:"novembre",12:"dicembre"}
AB = ["Gen","Feb","Mar","Apr","Mag","Giu","Lug","Ago","Set","Ott","Nov","Dic"]

def ps(v):
    return "".join(f"<p>{e(p)}</p>" for p in (v or []) if p)

def scelte(nome, leg, voci):
    r = f'<div class="fld"><fieldset><legend>{leg}</legend><div class="scelte">'
    for i, (a, v, t) in enumerate(voci):
        r += f'<input type="radio" name="{nome}" id="{a}" value="{v}"{" checked" if i == 0 else ""}><label for="{a}">{t}</label>'
    return r + "</div></fieldset></div>"

def stagione(d):
    a = d.get("apertura") or {}
    if a.get("tutto_anno"):
        return ("Tutto l'anno", "Aperto tutto l'anno", "")
    if not a.get("dal") or not a.get("al"):
        return None
    y1, m1, g1 = a["dal"].split("-"); y2, m2, g2 = a["al"].split("-")
    attr = f' data-apre="{m1}-{g1}" data-chiude="{m2}-{g2}" data-stagione="Nel {y1} è aperto dal {g1}/{m1} al {g2}/{m2}. La struttura ti conferma le date."'
    return (f"{AB[int(m1)-1]} - {AB[int(m2)-1]}", f"Dal {g1}/{m1} al {g2}/{m2} {y1}", attr)

def modulo(d, tratt, camere, stag_attr):
    sel = f'<div class="fld"><label for="trattamento">Trattamento</label><select id="trattamento" name="trattamento">{"".join(f"<option>{e(t)}</option>" for t in tratt)}</select></div>' if tratt else ""
    cam = scelte("camera", "Camera", [("c0", "Consigliatemi voi", "Consigliatemi voi")] + [(f"c{i+1}", e(c), e(c)) for i, c in enumerate(camere)]) if camere else ""
    nome = e(d["nome"])
    return f'''<form class="modulo" id="quote" novalidate data-modo="richiesta" data-struttura="{e(d["slug"])}" data-nome="{nome}"{stag_attr}>
      <div id="campi">
        <div class="modulo-passi" aria-hidden="true"><span class="on" id="st1">1. Date e persone</span><span id="st2">2. Come ti rispondono</span></div>
        <div id="step1">
          <div class="righe2">
            <div class="fld" id="f-in"><label for="arrivo">Arrivo</label><input type="date" id="arrivo" name="arrivo" required><p class="err">Scegli la data di arrivo.</p></div>
            <div class="fld" id="f-out"><label for="partenza">Partenza</label><input type="date" id="partenza" name="partenza" required><p class="err">La partenza deve venire dopo l'arrivo.</p></div>
          </div>
          <p class="h-avviso" id="hAvviso" hidden></p>
          <label class="spunta"><input type="checkbox" id="flex" name="date_flessibili"><span>Le mie date sono flessibili (±3 giorni)</span></label>
          <div class="righe2">
            <div class="fld"><label for="adulti">Adulti</label><select id="adulti" name="adulti"><option>1</option><option selected>2</option><option>3</option><option>4</option><option>5</option><option>6</option></select></div>
            <div class="fld"><label for="bambini">Bambini</label><select id="bambini" name="bambini"><option selected>Nessuno</option><option>1</option><option>2</option><option>3</option><option>4</option></select></div>
          </div>
          {sel}
          <p class="h-scelta" id="hScelta" hidden></p>
          <button type="button" class="btn btn-red tutta" id="toStep2">Chiedi prezzo e disponibilità</button>
          <p class="priv">Nessun dato personale in questo passo.</p>
        </div>
        <div id="step2" hidden>
          <p class="recap" id="recap"></p>
          {cam}
          {scelte("canale", "Come preferisci ricevere la risposta?", [("ch1", "Email", "Email"), ("ch2", "WhatsApp", "WhatsApp"), ("ch3", "Telefonata", "Telefonata")])}
          <div class="fld" id="f-name"><label for="nome">Nome</label><input type="text" id="nome" name="nome" autocomplete="given-name" required><p class="err">Scrivi il tuo nome.</p></div>
          <div class="righe2">
            <div class="fld" id="f-mail"><label for="email">Email <span id="mail-opt" hidden>(facoltativa)</span></label><input type="email" id="email" name="email" autocomplete="email"><p class="err">Serve un'email valida.</p></div>
            <div class="fld" id="f-tel"><label for="tel">Telefono <span id="tel-opt">(facoltativo)</span></label><input type="tel" id="tel" name="tel" autocomplete="tel" inputmode="tel"><p class="err">Serve un numero per risponderti così.</p></div>
          </div>
          <div class="fld" id="f-slot" hidden><label for="fascia">Quando ti chiamano?</label><select id="fascia" name="fascia"><option>Mattina (9-13)</option><option>Pomeriggio (14-18)</option><option>Sera (18-20)</option></select></div>
          <div class="fld"><label for="note">Note</label><textarea id="note" name="note" rows="3" placeholder="Celiachia, culla, arrivo in tarda serata..."></textarea></div>
          <label class="spunta"><input type="checkbox" id="anche" name="anche_simili"><span>Se qui non c'è posto, girate la richiesta a strutture simili in zona</span></label>
          <button type="submit" class="btn btn-red tutta" id="sendBtn">Invia la richiesta</button>
          <button type="button" class="indietro" id="toStep1">Modifica date e persone</button>
          <p class="priv">Gratis e senza impegno. I tuoi dati vanno solo a questa struttura, e a quelle simili se spunti la casella.</p>
        </div>
      </div>
      <div class="fatto" id="fatto" tabindex="-1" role="status" hidden><h3>Fatto. Ora tocca a loro.</h3><p id="doneMsg"></p></div>
    </form>'''

LOGHI = {
 "google": '<svg viewBox="0 0 48 48" aria-hidden="true"><path fill="#FFC107" d="M43.6 20.1H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3l5.7-5.7C34 6.1 29.3 4 24 4 13 4 4 13 4 24s9 20 20 20 20-9 20-20c0-1.3-.1-2.6-.4-3.9z"/><path fill="#FF3D00" d="M6.3 14.7l6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/><path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-8l-6.5 5C9.5 39.6 16.2 44 24 44z"/><path fill="#1976D2" d="M43.6 20.1H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C36.9 39.2 44 34 44 24c0-1.3-.1-2.6-.4-3.9z"/></svg>',
 "booking": '<svg viewBox="0 0 48 48" aria-hidden="true"><rect width="48" height="48" rx="10" fill="#003B95"/><path fill="#fff" d="M15 11h9.5c5 0 8.2 2.6 8.2 6.7 0 2.4-1.2 4.3-3.2 5.3 2.9.9 4.6 3.2 4.6 6.2 0 4.7-3.5 7.8-9 7.8H15zm9 10.4c2.2 0 3.6-1.2 3.6-3.1S26.2 15.3 24 15.3h-3.8v6.1zm.6 11.3c2.6 0 4.2-1.4 4.2-3.6s-1.6-3.6-4.2-3.6h-4.4v7.2z"/><circle cx="36" cy="34.5" r="2.6" fill="#0896FF"/></svg>',
 "tripadvisor": '<svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="22" fill="#34E0A1"/><path fill="#000" d="M24 15.6c3.9 0 7.5.9 10.5 2.6l3.2-3.5h-7.1C27.9 13 26 12.7 24 12.7s-3.9.3-6.6 2h-7.1l3.2 3.5c3-1.7 6.6-2.6 10.5-2.6zm-8.4 4.1a6.9 6.9 0 1 0 0 13.8 6.9 6.9 0 0 0 0-13.8zm16.8 0a6.9 6.9 0 1 0 0 13.8 6.9 6.9 0 0 0 0-13.8zM24 30.9l-2.3 2.5-2.1-2.4a9.3 9.3 0 0 1-4 2.5 9.4 9.4 0 0 0 8.4 4.8 9.4 9.4 0 0 0 8.4-4.8 9.3 9.3 0 0 1-4-2.5l-2.1 2.4z"/><circle cx="15.6" cy="26.6" r="3.4" fill="#fff"/><circle cx="32.4" cy="26.6" r="3.4" fill="#fff"/><circle cx="15.6" cy="26.6" r="1.6" fill="#000"/><circle cx="32.4" cy="26.6" r="1.6" fill="#000"/></svg>',
}
NOMI = {"google": "Google", "booking": "Booking.com", "tripadvisor": "Tripadvisor"}
def voto(r, k, scala):
    v = (r or {}).get(k) or {}
    if not v.get("voto"):
        return ""
    n = f'<em>{v["numero"]} recensioni</em>' if v.get("numero") else ""
    try:
        q = float(str(v["voto"]).replace(",", ".")) / scala * 100
    except ValueError:
        q = 0
    return f'<div class="h-voto"><span class="h-logo">{LOGHI[k]}</span><div><span class="h-marca">{NOMI[k]}</span><b>{e(v["voto"])}<small>/{scala}</small></b><i class="h-barra" aria-hidden="true"><i style="width:{q:.0f}%"></i></i>{n}</div></div>'

VICINI = {
    "hotel-alba": ["le-dune-suite-hotel", "tenuta-doxi", "casale-donna-rosa"],
    "le-dune-suite-hotel": ["hotel-alba", "tenuta-doxi", "casale-donna-rosa"],
    "hotel-albania": ["livantea", "borgo-primizia", "hotel-alba-chiara"],
    "livantea": ["hotel-albania", "borgo-primizia", "hotel-alba-chiara"],
    "la-casarana": ["marini-hotel-bb", "hotel-picchio", "scirocco-boutique-eco-hotel"],
}

def scheda_vicina(sl):
    """Card di una struttura gia' in sito, letta dalla sua pagina: nome, luogo, prima foto, stelle, claim."""
    pg = B + f"hotel/{sl}/index.html"
    if not os.path.exists(pg):
        return ""
    h = open(pg, encoding="utf-8").read()
    m = re.search(r'<h1>(.*?)<', h); nm = m.group(1).strip() if m else sl
    m = re.search(r'aria-label="(\d) stelle"', h); st = int(m.group(1)) if m else 0
    m = re.search(r'class="dove">(.*?)</p>', h); dv = re.sub(r"\s*\u00b7.*$", "", m.group(1)) if m else ""
    m = re.search(r'<figure class="ph"><img src="([^"]+)"', h); im = m.group(1) if m else ""
    if im and not im.startswith("http"):
        im = f"../{sl}/{im}"
    m = re.search(r'class="h-claim">(.*?)</p>', h); cl = m.group(1) if m else ""
    top = '<span class="top">Struttura Top</span>' if 'Struttura Top' in h else ""
    stl = f'<small><span aria-hidden="true">{"\u2605" * st}</span><span class="sr">{st} stelle</span></small>' if st else ""
    return (f'<article class="scard"><a class="ph" href="../{sl}/" tabindex="-1" aria-hidden="true"><img src="{im}" alt="" loading="lazy">{top}</a>'
            f'<div class="sbody"><span class="loc">{dv}</span><h3 class="nome"><a href="../{sl}/">{nm}</a>{stl}</h3>'
            f'{f"<p class=\"perche-c\">{cl}</p>" if cl else ""}'
            f'<div class="sfoot"><a class="btn btn-navy btn-sm" href="../{sl}/">Vedi la scheda</a></div></div></article>')

MESI_RE = re.compile(r"^(gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre|novembre|dicembre|bassa stagione|alta stagione)$", re.I)
AB3 = {"gennaio": "Gen", "febbraio": "Feb", "marzo": "Mar", "aprile": "Apr", "maggio": "Mag", "giugno": "Giu", "luglio": "Lug", "agosto": "Ago", "settembre": "Set", "ottobre": "Ott", "novembre": "Nov", "dicembre": "Dic", "bassa stagione": "Bassa", "alta stagione": "Alta"}

def _num(s):
    n = [int(x) for x in re.findall(r"\d+", s.replace(".", "").lstrip("~ "))]
    low = s.lower()
    if not n:
        return None
    if "oltre" in low or low.startswith("da "):
        return (n[0], None)
    return (n[0], n[-1] if len(n) > 1 else n[0])

def fasce(pr):
    """Grafico a colonne delle fasce per mese; il resto (spiaggia, tessera, pacchetti) in etichette sotto."""
    mesi, altre = [], []
    for a, b in pr["righe"]:
        (mesi if MESI_RE.match(a.strip()) else altre).append((a, b))
    if not mesi:
        return f'<div class="listino"><dl>{"".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in pr["righe"])}</dl></div>'
    vals = [_num(b) for _, b in mesi]
    top = max([v[1] or v[0] for v in vals if v] + [1])
    mx = top * 1.25 if any(v and v[1] is None for v in vals) else top * 1.1
    cols = []
    for (a, b), v in zip(mesi, vals):
        lab = AB3.get(a.strip().lower(), a[:3])
        if not v:
            cols.append(f'<div class="h-fascia vuota"><i><b>?</b></i><span class="v">{e(b)}</span><span class="m">{lab}</span></div>')
            continue
        lo, hi = v
        stima = b.strip().startswith("~")
        aperta = hi is None
        hi = hi if hi is not None else mx
        txt = f"{lo}+ €" if aperta else (f"{lo} €" if lo == hi else f"{lo}-{hi} €")
        if stima:
            txt = f"~{txt}<small>stima</small>"
        cols.append(f'<div class="h-fascia{" aperta" if aperta else ""}{" stima" if stima else ""}" style="--lo:{lo/mx*100:.1f}%;--h:{max((hi-lo)/mx*100,7):.1f}%"><i><b></b></i><span class="v">{txt}</span><span class="m">{lab}</span></div>')
    chips = f'<ul class="h-extra">{"".join(f"<li><b>{e(a)}</b> {e(b)}</li>" for a, b in altre)}</ul>' if altre else ""
    leg = '<p class="h-stima-nota">I mesi con ~ sono una nostra stima, fatta sui mesi vicini: il prezzo vero te lo dà la struttura.</p>' if any(b.strip().startswith("~") for _, b in mesi) else ""
    return f'<div class="h-fasce" role="img" aria-label="Fasce di prezzo per mese: {e("; ".join(f"{a} {b}" for a, b in mesi))}">{"".join(cols)}</div>{chips}{leg}'

def fatto(a, b):
    """Voce di 'spiaggia e parcheggio': la prima frase e' la risposta, in evidenza; il resto e' il dettaglio."""
    parti = re.split(r"(?<=[.!?])\s+", b.strip(), maxsplit=1)
    testa = parti[0]; coda = parti[1] if len(parti) > 1 else ""
    return f'<div><dt>{e(a)}</dt><dd><b>{e(testa)}</b>{f"<span>{e(coda)}</span>" if coda else ""}</dd></div>'

def genera(d):
    nome = d["nome"]; slug = d["slug"]
    R = "../../"
    stelle = int(d.get("stelle") or 0)
    stelline = f' <small aria-label="{stelle} stelle">{"★" * stelle}</small>' if stelle else ""
    dove = " · ".join(x for x in (d.get("luogo"), d.get("costa")) if x)
    # galleria
    foto = d.get("foto") or []
    fig = "".join(f'<figure class="ph"><img src="{e(f["src"])}" alt="{e(f.get("alt") or nome)}"{" fetchpriority=\"high\"" if i == 0 else " loading=\"lazy\"" if i > 4 else ""}></figure>' for i, f in enumerate(foto))
    pochi = " pochi" if len(foto) < 5 else ""
    tutte = f'<button type="button" class="h-gal-tutte" id="hGalTutte" hidden>Tutte le {len(foto)} foto</button>' if len(foto) > 5 else ""
    gal = f'<div class="h-gal-box"><div class="h-gal{pochi}" id="hGal" tabindex="0" role="group" aria-label="Foto di {e(nome)}" data-nome="{e(nome)}" data-titolo="Com\'è, prima di arrivarci">{fig}</div>{tutte}</div>' if foto else ""
    # numeri in evidenza
    st = stagione(d)
    tratt = d.get("trattamenti") or []
    camere = d.get("camere") or []
    tile = []
    sp = d.get("spiaggia") or {}
    if sp.get("minuti_piedi"):
        tile.append(f'<div><span class="h-marca">Al mare</span><b class="piccolo">{e(sp["minuti_piedi"])}</b><em>{e(sp.get("tipo_breve") or "a piedi")}</em></div>')
    rc0 = d.get("recensioni") or {}
    for k, sc in (("google", 5), ("booking", 10), ("tripadvisor", 5)):
        v = rc0.get(k) or {}
        if v.get("voto"):
            tile.append(f'<div><span class="h-marca"><i class="h-logo">{LOGHI[k]}</i>{NOMI[k]}</span><b>{e(v["voto"])}<small>/{sc}</small></b><em>{v["numero"]} recensioni</em></div>' if v.get("numero") else f'<div><span class="h-marca"><i class="h-logo">{LOGHI[k]}</i>{NOMI[k]}</span><b>{e(v["voto"])}<small>/{sc}</small></b></div>')
    if d.get("n_camere"):
        tile.append(f'<div><span class="h-marca">Camere</span><b>{d["n_camere"]}</b><em>{e(d.get("n_camere_nota") or "")}</em></div>')
    if st:
        tile.append(f'<div><span class="h-marca">Stagione</span><b class="piccolo">{e(st[0])}</b><em>{e(st[1])}</em></div>')
    if d.get("risposta"):
        tile.append(f'<div><span class="h-marca">Ti rispondono</span><b class="piccolo">{e(d["risposta"])}</b><em>tempo medio di risposta</em></div>')
    motivi = d.get("tre_motivi") or []
    forza = f'<div class="h-forza"><div class="h-numeri">{"".join(tile[:4])}</div>{f'<div class="h-motivi"><span>Perché sceglierlo</span><ol>{"".join(f"<li>{e(m)}</li>" for m in motivi)}</ol></div>' if motivi else ""}{ONDA}</div>' if tile else ""
    # com'è
    cons = f'<aside class="zc" aria-label="Il consiglio di chi ci vive"><img src="{R}images/sole.svg" alt="" width="52" height="52" loading="lazy"><div><b>Il consiglio di chi ci vive</b>{e(d["consiglio"])}</div></aside>' if d.get("consiglio") else ""
    come = f'<section class="h-sez"><div class="shead"><div><h2>Com\'è {e(nome)}</h2></div></div><div class="testo-h">{ps(d.get("descrizione"))}</div>{cons}</section>'
    # spiaggia e parcheggio: le due cose che chiedono prima di prenotare
    fatti = d.get("fatti") or []
    fatti_b = f'<section class="h-sez" id="spiaggia"><div class="shead"><div><h2>{e(d.get("fatti_titolo") or "Spiaggia, parcheggio e le altre cose che chiedono tutti")}</h2><p>Le risposte brevi. Il resto lo chiedi nella richiesta.</p></div></div><dl class="h-fatti">{"".join(fatto(a, b) for a, b in fatti)}</dl></section>' if fatti else ""
    # camere
    carte = ""
    for i, c in enumerate(camere):
        img = f'<div class="ph"><img loading="lazy" src="{e(c["foto"])}" alt="{e(c["nome"])}"></div>' if c.get("foto") else ""
        meta = " · ".join(x for x in (f'{c["mq"]} mq' if c.get("mq") else "", f'fino a {c["persone"]} persone' if c.get("persone") else "", c.get("vista") or "") if x)
        carte += f'<article class="pezzo">{img}<div class="corpo"><h3>{e(c["nome"])}</h3>{f"<p class=h-cam-meta>{e(meta)}</p>" if meta else ""}<p>{e(c.get("testo") or "")}</p><button type="button" class="btn btn-ghost h-cam" data-camera="c{i+1}">Richiedi questa camera</button></div></article>'
    camere_b = f'<section class="h-sez" id="camere"><div class="shead"><div><h2>Le camere</h2>{ps([d.get("camere_intro")])}</div></div><div class="camere">{carte}</div></section>' if carte else ""
    # servizi
    sv = d.get("servizi") or {}
    grp = "".join(f'<div><h3>{t}</h3><ul class="h-serv">{"".join(f"<li>{ICO}<span>{e(x)}</span></li>" for x in v)}</ul></div>' for t, v in (("In struttura", sv.get("hotel")), ("In camera", sv.get("camera")), ("Per i bambini", sv.get("bimbi")), ("Benessere", sv.get("benessere"))) if v)
    serv_b = f'<section class="h-sez" id="servizi"><div class="shead"><div><h2>I servizi</h2></div></div><div class="h-serv-griglia">{grp}</div></section>' if grp else ""
    # tavola
    tav = d.get("tavola") or {}
    tav_b = ""
    if tav.get("testo"):
        righe = "".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in (tav.get("fatti") or []))
        tav_b = f'<section class="h-sez" id="tavola"><div class="shead"><div><h2>A tavola</h2></div></div><div class="testo-h">{ps(tav["testo"])}</div>{f"<dl class=h-fatti>{righe}</dl>" if righe else ""}</section>'
    # prezzi
    pr = d.get("prezzi") or {}
    lis = ""
    if pr.get("righe"):
        batt = f'<p class="h-battuta">{e(pr["battuta"])}</p>' if pr.get("battuta") else ""
        cond = f'<p class="h-prezzi-nota">{e(pr["condizioni"])}</p>' if pr.get("condizioni") else ""
        lis = f'<section class="h-sez" id="prezzi"><div class="shead"><div><h2>Quanto costa, più o meno</h2><p>{e(pr.get("nota") or "Fasce a camera a notte. Il prezzo vero te lo dà la struttura, sulle tue date.")}</p></div></div>{fasce(pr)}{batt}{cond}</section>'
    # recensioni
    rc = d.get("recensioni") or {}
    rec_b = ""
    if rc:
        voti = voto(rc, "google", 5) + voto(rc, "booking", 10) + voto(rc, "tripadvisor", 5)
        pos = "".join(f'<li><b>{e(t["tema"])}</b> <q>{e(t["cit"])}</q> <small>{e(t.get("fonte") or "")}</small></li>' for t in (rc.get("temi_positivi") or []))
        sap = "".join(f"<li>{e(x)}</li>" for x in (rc.get("da_sapere") or []))
        frase = f'<blockquote class="h-frase"><p>«{e(rc["frase"])}»</p><cite>{e(rc.get("frase_fonte") or "un ospite")}</cite></blockquote>' if rc.get("frase") else ""
        rec_b = f'''<section class="h-sez" id="recensioni"><div class="shead"><div><h2>Cosa dicono gli ospiti</h2><p>{e(rc.get("nota") or "Letto per te su Google, Booking e Tripadvisor. Voti al " + (rc.get("data") or "momento della lettura") + ".")}</p></div></div>
    {f'<div class="h-voti">{voti}</div>' if voti else ""}{frase}
    <div class="pc"><div class="si" style="background:var(--white)"><h3>Tornano sempre su</h3><ul class="h-temi">{pos}</ul></div><div class="h-prima"><h3>Da sapere prima</h3><ul class="h-sapere">{sap or "<li>Niente di particolare: te lo diremmo.</li>"}</ul></div></div></section>'''
    # per chi
    pc = d.get("per_chi") or {}
    pc_b = f'<section class="h-sez"><div class="shead"><div><h2>Per chi è, e per chi no</h2><p>Meglio dirselo subito.</p></div></div><div class="pc"><div class="si" style="background:var(--white)"><h3>È il posto giusto per</h3><ul>{"".join(f"<li>{e(x)}</li>" for x in pc.get("si", []))}</ul></div><div class="no"><h3>Meglio altrove se</h3><ul>{"".join(f"<li>{e(x)}</li>" for x in pc.get("no", []))}</ul></div></div></section>' if pc else ""
    # dintorni: la cartina della marina (stesso blocco delle pagine destinazione, stesso livello di cartella)
    dint = ""
    pm = B + f"salento/{d['marina']}/index.html"
    if os.path.exists(pm):
        tm = open(pm, encoding="utf-8").read()
        if '<div class="bf-griglia">' in tm:
            blk = tm[tm.index('<div class="bf-griglia">'):tm.index('<div class="richiami tre bf-sotto">')]
            blk = blk.replace(f'href="../../salento/{d["marina"]}/"', 'href="#qui"')
            tit = f"Cosa raggiungi da {e(d.get('marina_nome') or nome)}"
            dint = f'<section class="h-sez" id="dove"><div class="shead"><div><h2 class="kw">{tit}</h2><p class="claim2">{e(d.get("dintorni_claim") or "Scegli una base. Il resto sta a un giro di macchina.")}</p></div></div>{blk}</section>'
    if not dint and d.get("dintorni"):
        li = "".join(f'<li><a href="{R}{e(x["href"])}">{e(x["nome"])}</a><small>{e(x["dist"])}</small></li>' if x.get("href") else f'<li><span>{e(x["nome"])}</span><small>{e(x["dist"])}</small></li>' for x in d["dintorni"])
        dint = f'<section class="h-sez" id="dove"><div class="shead"><div><h2 class="kw">Cosa raggiungi da {e(d.get("marina_nome") or nome)}</h2><p class="claim2">{e(d.get("dintorni_claim") or "")}</p></div></div><div class="richiami-l h-dintorni"><ul>{li}</ul></div></section>'
    # faq
    fq = d.get("faq") or []
    faq_b = f'<section class="h-sez"><div class="shead"><div><h2>Le domande che ci fanno</h2></div></div><div class="faq">{"".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in fq)}</div></section>' if fq else ""
    # altre strutture vicine (chiusura con un passo avanti, al posto delle fonti)
    vic = []
    for sl in VICINI.get(d["slug"], []):
        c = scheda_vicina(sl)
        if c:
            vic.append(c)
    tras = ""
    if vic:
        tras = f'<section class="h-sez" id="vicini"><div class="shead"><div><h2>Altre strutture vicine</h2><p>Se questa non ti convince, queste stanno a un giro di macchina. Prima la stessa marina, poi la stessa costa.</p></div></div><div class="griglia g3">{"".join(vic)}</div><p class="h-vicini-nota">Non sai quale scegliere? <a href="{R}index.html#quiz">Dicci chi viene</a>: scrivi una volta sola e ti risponde chi ti ospita, non un call center.</p></section>'
    # prezzo in card
    da = pr.get("da")
    prezzo_html = f'<div class="h-prezzo"><p><span>Da</span> <b>€ {da}</b> <span>{e(pr.get("da_unita") or "a camera a notte")}</span></p><small>{e(pr.get("da_nota") or "")}</small></div>' if da else '<div class="h-prezzo"><p><b>Chiedi il prezzo</b></p></div>'
    barra = f"<b>Da € {da}</b> {e(pr.get('da_unita') or 'a camera a notte')}<br>{e(pr.get('da_nota') or '')}" if da else f"<b>{e(nome)}</b>"
    claim = f'<p class="h-claim">{e(d["claim"])}</p>' if d.get("claim") else ""
    bollini = '<p class="h-bollini"><span class="partner">Partner ufficiale Salento.it</span>' + ('<span class="top aperta">Struttura Top</span>' if d.get("top", True) else "") + "</p>"
    corpo = f'''<div class="wrap h-griglia">
<div class="h-col">
  <div class="h-testa">
    <nav aria-label="Percorso"><ol class="crumbs chiari" style="padding:0"><li><a href="{R}index.html">Salento.it</a></li><li><a href="{R}hotel/">Hotel</a></li><li><a href="{R}salento/{e(d["marina"])}/">{e(d.get("marina_nome") or d["marina"])}</a></li><li aria-current="page">{e(nome)}</li></ol></nav>
    <h1>{e(nome)}{stelline}</h1>
    <p class="dove">{e(dove)}</p>
    {bollini}
    {claim}
  </div>
  {gal}
  <p class="h-lead">{e(d.get("lead") or "")}</p>
  {forza}
  {come}
  {fatti_b}
  {camere_b}
  <section class="prenota h-come"><h2>Chiedi a {e(nome)}.</h2><ol class="passi"><li><b>Scegli le date.</b> Un minuto, due passi.</li><li><b>Ti risponde la struttura.</b> Con prezzo e disponibilità veri{f", di solito {e(d['risposta']).lower()}" if d.get("risposta") else ""}.</li><li><b>Decidi tu.</b> Gratis e senza impegno.</li></ol></section>
  {serv_b}
  {tav_b}
  {lis}
  {rec_b}
  {pc_b}
  {dint}
  {faq_b}
  {tras}
</div>
<aside class="h-card" id="preventivo" tabindex="-1" aria-label="Chiedi prezzo e disponibilità">
  <button type="button" class="h-card-x" id="hChiudi" aria-label="Chiudi il modulo" hidden>×</button>
  {prezzo_html}
  {modulo(d, tratt, [c["nome"] for c in camere], st[2] if st else "")}
  <p class="h-canc">Ti risponde direttamente chi ti ospita. Gratis e senza impegno.</p>
</aside>
</div>
<div class="barra" id="barra"><span>{barra}</span><a class="btn btn-red btn-sm" href="#preventivo">Chiedi</a></div>
<script>
(function(){{
  var c=document.getElementById("preventivo"),f=document.getElementById("quote");
  if(!c||!f||matchMedia("(prefers-reduced-motion: reduce)").matches)return;
  var fermo=false,n=0;
  function stop(){{fermo=true;c.classList.remove("h-richiama");}}
  f.addEventListener("focusin",stop);f.addEventListener("input",stop);f.addEventListener("change",stop);
  function batti(){{
    if(fermo||n>=8||document.hidden)return;
    var r=c.getBoundingClientRect();
    if(r.bottom>0&&r.top<innerHeight){{n++;c.classList.add("h-richiama");setTimeout(function(){{c.classList.remove("h-richiama");}},2100);}}
  }}
  setTimeout(function(){{batti();setInterval(batti,10000);}},4000);
}})();
</script>
'''
    g = open(GUSCIO, encoding="utf-8").read()
    testa = g[:g.index('<main id="contenuto">') + len('<main id="contenuto">\n')]
    coda = g[g.index("\n</main>"):]
    testa = re.sub(r"<title>.*?</title>", f"<title>{e(nome)} · Salento.it</title>", testa)
    testa = re.sub(r'<meta name="description" content=".*?">', f'<meta name="description" content="{e(d.get("lead") or nome)}">', testa)
    testa = testa.replace("pagine.css?v=20261107l", "pagine.css?v=20261219k")
    # il menu nel guscio è già giusto; i link del percorso dentro al menu restano relativi a hotel/<slug>/
    out = B + f"hotel/{slug}/index.html"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(testa + corpo + coda)
    return out

if __name__ == "__main__":
    voluti = sys.argv[1:]
    n = 0
    for f in sorted(os.listdir(B + "dati/schede")):
        if not f.endswith(".json") or (voluti and f[:-5] not in voluti):
            continue
        d = json.load(open(B + "dati/schede/" + f, encoding="utf-8"))
        d.setdefault("slug", f[:-5])
        print("scritta", genera(d)); n += 1
    print("schede", n)
