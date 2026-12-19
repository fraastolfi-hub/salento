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

def voto(r, k, scala):
    v = (r or {}).get(k) or {}
    if not v.get("voto"):
        return ""
    n = f'<em>{v["numero"]} recensioni</em>' if v.get("numero") else ""
    return f'<div><span class="h-marca">{k.capitalize() if k != "tripadvisor" else "Tripadvisor"}</span><b>{e(v["voto"])}<small>/{scala}</small></b>{n}</div>'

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
    if d.get("n_camere"):
        tile.append(f'<div><span class="h-marca">Camere</span><b>{d["n_camere"]}</b><em>{e(d.get("n_camere_nota") or "")}</em></div>')
    if st:
        tile.append(f'<div><span class="h-marca">Stagione</span><b class="piccolo">{e(st[0])}</b><em>{e(st[1])}</em></div>')
    if d.get("risposta"):
        tile.append(f'<div><span class="h-marca">Ti rispondono</span><b class="piccolo">{e(d["risposta"])}</b><em>dice la struttura</em></div>')
    motivi = d.get("tre_motivi") or []
    forza = f'<div class="h-forza"><div class="h-numeri">{"".join(tile[:4])}</div>{f"<blockquote>{e(' · '.join(motivi))}</blockquote>" if motivi else ""}{ONDA}</div>' if tile else ""
    # com'è
    cons = f'<aside class="zc" aria-label="Il consiglio di chi ci lavora"><img src="{R}images/sole.svg" alt="" width="52" height="52" loading="lazy"><div><b>Il consiglio di chi ci lavora</b>{e(d["consiglio"])}</div></aside>' if d.get("consiglio") else ""
    come = f'<section class="h-sez"><div class="shead"><div><h2>Com\'è {e(nome)}</h2></div></div><div class="testo-h">{ps(d.get("descrizione"))}</div>{cons}</section>'
    # spiaggia e parcheggio: le due cose che chiedono prima di prenotare
    fatti = d.get("fatti") or []
    fatti_b = f'<section class="h-sez" id="spiaggia"><div class="shead"><div><h2>{e(d.get("fatti_titolo") or "Spiaggia, parcheggio e le altre cose che chiedono tutti")}</h2><p>Risposte della struttura, non nostre.</p></div></div><dl class="h-fatti">{"".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in fatti)}</dl></section>' if fatti else ""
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
        lis = f'<section class="h-sez" id="prezzi"><div class="shead"><div><h2>Quanto costa, più o meno</h2><p>{e(pr.get("nota") or "Fasce indicate dalla struttura. Il prezzo vero te lo dice lei, sulle tue date.")}</p></div></div><div class="listino"><dl>{"".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in pr["righe"])}</dl>{f"<p class=h-prezzi-nota>{e(pr['condizioni'])}</p>" if pr.get("condizioni") else ""}</div></section>'
    # recensioni
    rc = d.get("recensioni") or {}
    rec_b = ""
    if rc:
        voti = voto(rc, "google", 5) + voto(rc, "booking", 10) + voto(rc, "tripadvisor", 5)
        pos = "".join(f'<li><b>{e(t["tema"])}</b> <q>{e(t["cit"])}</q> <small>{e(t.get("fonte") or "")}</small></li>' for t in (rc.get("temi_positivi") or []))
        neg = "".join(f'<li><b>{e(t["tema"])}</b> <q>{e(t["cit"])}</q> <small>{e(t.get("fonte") or "")}</small></li>' for t in (rc.get("temi_negativi") or []))
        frase = f'<blockquote class="h-frase"><p>«{e(rc["frase"])}»</p><cite>{e(rc.get("frase_fonte") or "un ospite")}</cite></blockquote>' if rc.get("frase") else ""
        rec_b = f'''<section class="h-sez" id="recensioni"><div class="shead"><div><h2>Cosa dicono gli ospiti</h2><p>{e(rc.get("nota") or "Letto per te su Google, Booking e Tripadvisor. Voti al " + (rc.get("data") or "momento della lettura") + ".")}</p></div></div>
    {f'<div class="h-numeri h-voti">{voti}</div>' if voti else ""}{frase}
    <div class="pc"><div class="si" style="background:var(--white)"><h3>Tornano sempre su</h3><ul class="h-temi">{pos}</ul></div><div class="no"><h3>Qualcuno si lamenta di</h3><ul class="h-temi">{neg or "<li>Niente che torni spesso.</li>"}</ul></div></div></section>'''
    # per chi
    pc = d.get("per_chi") or {}
    pc_b = f'<section class="h-sez"><div class="shead"><div><h2>Per chi è, e per chi no</h2><p>Lo dice la struttura stessa. Meglio dirselo subito.</p></div></div><div class="pc"><div class="si" style="background:var(--white)"><h3>È il posto giusto per</h3><ul>{"".join(f"<li>{e(x)}</li>" for x in pc.get("si", []))}</ul></div><div class="no"><h3>Meglio altrove se</h3><ul>{"".join(f"<li>{e(x)}</li>" for x in pc.get("no", []))}</ul></div></div></section>' if pc else ""
    # dintorni
    dn = d.get("dintorni") or []
    dint = ""
    if dn:
        li = "".join(f'<li><a href="{R}{e(x["href"])}">{e(x["nome"])}</a><small>{e(x["dist"])}</small></li>' if x.get("href") else f'<li><span>{e(x["nome"])}</span><small>{e(x["dist"])}</small></li>' for x in dn)
        dint = f'<section class="h-sez" id="dove"><div class="shead"><div><h2 class="kw">Cosa raggiungi da {e(d.get("marina_nome") or nome)}</h2><p class="claim2">{e(d.get("dintorni_claim") or "Una base comoda. Il resto sta a un giro di macchina.")}</p></div></div><div class="richiami-l h-dintorni"><ul>{li}</ul></div></section>'
    # faq
    fq = d.get("faq") or []
    faq_b = f'<section class="h-sez"><div class="shead"><div><h2>Le domande che ci fanno</h2></div></div><div class="faq">{"".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in fq)}</div></section>' if fq else ""
    # trasparenza
    fonti = d.get("fonti") or []
    conf = d.get("da_confermare") or []
    tras = ""
    if fonti or conf:
        tras = f'<section class="h-sez h-fonti"><div class="shead"><div><h2>Da dove vengono queste informazioni</h2></div></div><p>{e(d.get("fonti_testo") or "Dal questionario compilato dalla struttura, dal suo sito e dalle recensioni pubbliche. Non ci abbiamo dormito: te lo diciamo.")}</p>{f"<p><b>Da confermare con la struttura:</b> {e('; '.join(conf))}.</p>" if conf else ""}</section>'
    # prezzo in card
    da = pr.get("da")
    prezzo_html = f'<div class="h-prezzo"><p><span>Da</span> <b>€ {da}</b> <span>{e(pr.get("da_unita") or "a camera a notte")}</span></p><small>{e(pr.get("da_nota") or "")}</small></div>' if da else '<div class="h-prezzo"><p><b>Chiedi il prezzo</b></p></div>'
    barra = f"<b>Da € {da}</b> {e(pr.get('da_unita') or 'a camera a notte')}<br>{e(pr.get('da_nota') or '')}" if da else f"<b>{e(nome)}</b>"
    claim = f'<p class="h-claim">{e(d["claim"])}</p>' if d.get("claim") else ""
    bollini = f'<p class="h-bollini">{d["bollini"]}</p>' if d.get("bollini") else ""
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
'''
    g = open(GUSCIO, encoding="utf-8").read()
    testa = g[:g.index('<main id="contenuto">') + len('<main id="contenuto">\n')]
    coda = g[g.index("\n</main>"):]
    testa = re.sub(r"<title>.*?</title>", f"<title>{e(nome)} · Salento.it</title>", testa)
    testa = re.sub(r'<meta name="description" content=".*?">', f'<meta name="description" content="{e(d.get("lead") or nome)}">', testa)
    testa = testa.replace("pagine.css?v=20261107l", "pagine.css?v=20261219a")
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
