#!/usr/bin/env python3
"""Erzeugt die Google-Seiten (SEO) aus der allgemeinen Produktliste in demo.js.

Ausführen im Projektordner:  python3 tools/seo.py
Erzeugt: produkte/…, 1000-punkte-regel/, sitemap.xml, robots.txt
"""
import json, re, html, os, datetime, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://adr-scan.ch"
TODAY = datetime.date.today().isoformat()

src = open(os.path.join(ROOT, "demo.js"), encoding="utf-8").read()
data = json.loads(src[src.index("["): src.rindex("]") + 1])

def slug(s):
    s = s.lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss"), ("é", "e"), ("è", "e"), ("à", "a")):
        s = s.replace(a, b)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:70]

E = lambda x: html.escape(str(x), quote=True)
FACT = {0: None, 1: 50, 2: 3, 3: 1, 4: 0}
LIMIT = {1: 20, 2: 333, 3: 1000}
BKTXT = {0: "Beförderungskategorie 0 – keine Freistellung nach 1.1.3.6 möglich",
         1: "Beförderungskategorie 1 – Faktor 50, freigestellt bis 20 kg bzw. L",
         2: "Beförderungskategorie 2 – Faktor 3, freigestellt bis 333 kg bzw. L",
         3: "Beförderungskategorie 3 – Faktor 1, freigestellt bis 1000 kg bzw. L",
         4: "Kein Gefahrgut bzw. Beförderungskategorie 4 – zählt nicht zur 1000-Punkte-Grenze"}

fams = collections.OrderedDict()
for p in data:
    name = p["n"].split(" – ")[0].strip()
    fams.setdefault(name, []).append(p)

def un_of(p):
    m = re.match(r"UN (\d{4})", p.get("adr", ""))
    return m.group(1) if m else ""

def unit(p):
    return "L" if p.get("modus") == "Manuell Liter" else "kg"

CSS = """
:root{--ink:#16171a;--muted:#6b6f78;--line:#e7e5e0;--bg:#f5f3ef;--card:#fff;--orange:#ff8a00;--green:#12a150}
*{box-sizing:border-box}body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,Arial,sans-serif;background:var(--bg);color:var(--ink);line-height:1.55}
header{background:var(--ink);color:#fff}header .in{max-width:900px;margin:0 auto;padding:14px 20px;display:flex;align-items:center;gap:12px}
header a{color:#fff;text-decoration:none;font-weight:800}.logo{width:36px;height:36px;border-radius:10px;background:var(--orange);color:var(--ink);display:grid;place-items:center;font-size:12px;font-weight:900}
header nav{margin-left:auto;display:flex;gap:16px;font-size:14px}header nav a{font-weight:600;color:#ccd}
header nav a{white-space:nowrap}header nav a.app{background:var(--orange);color:var(--ink);padding:7px 12px;border-radius:10px;font-weight:800}
@media(max-width:640px){header .in{flex-wrap:wrap;padding:12px 16px;row-gap:8px}header nav{margin-left:0;width:100%;gap:14px;overflow-x:auto;font-size:13.5px;align-items:center}header nav a.app{margin-left:auto}}
main{max-width:900px;margin:0 auto;padding:24px 20px 60px}h1{font-size:30px;line-height:1.2;margin:8px 0 12px}h2{font-size:21px;margin:32px 0 10px}
.lead{font-size:18px;color:#333}.crumb{font-size:13px;color:var(--muted)}.crumb a{color:var(--muted)}
.card{background:var(--card);border-radius:18px;padding:18px;margin:14px 0;box-shadow:0 1px 2px rgba(0,0,0,.05)}
table{width:100%;border-collapse:collapse;font-size:15px}td,th{text-align:left;padding:9px 8px;border-top:1px solid var(--line);vertical-align:top}th{width:38%;color:var(--muted);font-weight:600}
code{background:var(--bg);padding:2px 6px;border-radius:6px;font-size:14px}
.cta{display:inline-block;background:var(--orange);color:var(--ink);font-weight:800;text-decoration:none;padding:14px 22px;border-radius:14px;margin:8px 0}
.tag{display:inline-block;font-size:12px;font-weight:800;padding:3px 9px;border-radius:99px;background:#e8eefc;color:#1d4ed8}.tag.b2{background:#fff1dc;color:#b45309}.tag.b1{background:#fde7e5;color:#b42318}.tag.b4{background:#e3f6ea;color:#12753f}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:10px}.grid a{display:block;background:#fff;border-radius:14px;padding:12px 14px;text-decoration:none;color:var(--ink)}.grid a:hover{outline:2px solid var(--orange)}
.grid small{display:block;color:var(--muted);font-size:12.5px}.note{font-size:13px;color:var(--muted)}
footer{max-width:900px;margin:0 auto;padding:20px;font-size:13px;color:var(--muted)}footer a{color:var(--muted)}
input,select{font:inherit;padding:10px;border-radius:10px;border:1px solid var(--line);background:#fff}
"""

def page(path, title, desc, body, jsonld=None):
    url = SITE + "/" + path + ("/" if path else "")
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    doc = f"""<!DOCTYPE html>
<html lang="de-CH">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/icon-512.png"><meta property="og:locale" content="de_CH">
<link rel="icon" href="/icon-192.png"><meta name="theme-color" content="#16171a">
<style>{CSS}</style>{ld}
<script src="/visit.js" defer></script>
</head>
<body>
<header><div class="in"><a href="/" class="logo">ADR</a><a href="/">ADR Scan</a>
<nav><a href="/produkte/">Produkte</a><a href="/1000-punkte-regel/">1000-Punkte</a><a href="/ratgeber/">Ratgeber</a><a href="/" class="app">App öffnen</a></nav></div></header>
<main>{body}</main>
<footer>ADR Scan · Beförderungspapier für Gefahrgut in Kleinmengen (ADR/SDR 1.1.3.6) ·
<a href="/produkte/">Alle Produkte</a> · <a href="/1000-punkte-regel/">1000-Punkte-Regel</a> · <a href="/ratgeber/">Ratgeber</a> · <a href="/ratgeber/befoerderungspapier/">Beförderungspapier</a> · <a href="/ratgeber/handwerkerregelung/">Handwerkerregelung</a><br>
Alle Angaben ohne Gewähr. Massgebend sind das ADR/SDR und das Sicherheitsdatenblatt des Herstellers (Abschnitt 14).</footer>
</body></html>
"""
    out = os.path.join(ROOT, path, "index.html") if path else os.path.join(ROOT, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(doc)
    return url

urls = []
cards = []
for name, items in fams.items():
    s = slug(name)
    main_p = next((p for p in items if p.get("frei") != "BEDINGT"), items[0])
    bk = main_p["bk"]; un = un_of(main_p); u = unit(main_p)
    adr_free = bk == 4
    title = (f"{name} – kein Gefahrgut? ADR-Einstufung" if adr_free else
             f"{name} transportieren: UN {un}, BK {bk}, Freimenge nach ADR" if un else f"{name} – ADR-Angaben")
    if adr_free:
        desc = f"{name}: in der Regel kein Gefahrgut nach ADR. Was das für den Transport bedeutet und wie du dein Beförderungspapier mit der 1000-Punkte-Regel erstellst."
    else:
        desc = (f"{name} (UN {un}) ist Beförderungskategorie {bk}. Ohne volle ADR-Pflichten bis {LIMIT[bk]} {u} transportieren "
                f"(1000-Punkte-Regel 1.1.3.6). ADR-Text fürs Beförderungspapier und Rechner.")
    rows = ""
    for p in items:
        var = p["n"].split(" – ", 1)[1] if " – " in p["n"] else "Standard"
        rows += "<div class='card'>" + (f"<h3 style='margin:0 0 8px'>{E(var)}</h3>" if len(items) > 1 else "") + "<table>"
        if p["bk"] != 4:
            rows += f"<tr><th>Angabe im Beförderungspapier</th><td><code>{E(p['adr'])}</code></td></tr>"
            rows += f"<tr><th>UN-Nummer</th><td>UN {E(un_of(p))}</td></tr>"
            rows += f"<tr><th>Beförderungskategorie</th><td>{p['bk']} (Faktor {FACT[p['bk']]})</td></tr>"
            if p["bk"] in LIMIT:
                rows += f"<tr><th>Freimenge, wenn nur dieses Produkt geladen ist</th><td><b>{LIMIT[p['bk']]} {unit(p)}</b> (= 1000 Punkte)</td></tr>"
                if p.get("kg"):
                    rows += f"<tr><th>Das sind höchstens</th><td><b>{int(LIMIT[p['bk']] // p['kg'])} × {E(p.get('geb') or p['vp'])}</b></td></tr>"
        else:
            rows += "<tr><th>Einstufung</th><td>Kein Gefahrgut nach ADR (gemäss üblichem Sicherheitsdatenblatt)</td></tr>"
        rows += f"<tr><th>Menge zählt in</th><td>{'Liter' if unit(p) == 'L' else 'kg'}</td></tr>"
        if p.get("geb"): rows += f"<tr><th>Übliches Gebinde</th><td>{E(p['geb'])}</td></tr>"
        if p.get("hinweis"): rows += f"<tr><th>Hinweis</th><td>{E(p['hinweis'])}</td></tr>"
        rows += "</table></div>"
    tagcls = {1: "b1", 2: "b2", 3: "", 4: "b4"}.get(bk, "")
    faq = []
    if not adr_free and bk in LIMIT:
        q1 = f"Wie viel {name} darf ich ohne volle ADR-Pflichten transportieren?"
        a1 = (f"{name} gehört zur Beförderungskategorie {bk} mit Faktor {FACT[bk]}. Wenn nur dieses Produkt geladen ist, "
              f"sind bis zu {LIMIT[bk]} {u} nach ADR 1.1.3.6 (1000-Punkte-Regel) freigestellt. Bei gemischten Ladungen werden die Punkte aller Produkte zusammengezählt.")
        q2 = f"Was muss bei {name} ins Beförderungspapier?"
        a2 = f"Die Angabe lautet zum Beispiel: {main_p['adr']}. Dazu kommen die Menge, die Anzahl und Art der Versandstücke, Absender, Empfänger und bei Anwendung von 1.1.3.6 die Gesamtmenge je Beförderungskategorie."
        q3 = "Welche Pflichten gelten trotz Freistellung?"
        a3 = "Auch unterhalb der 1000-Punkte-Grenze müssen unter anderem ein Beförderungspapier mitgeführt, die Versandstücke korrekt verpackt, gekennzeichnet und gesichert sowie ein Feuerlöscher (mind. 2 kg) mitgeführt werden. Im Zweifel die Gefahrgutbeauftragte Person fragen."
        faq = [(q1, a1), (q2, a2), (q3, a3)]
    faq_html = "".join(f"<h3>{E(q)}</h3><p>{E(a)}</p>" for q, a in faq)
    jsonld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]} if faq else None
    body = f"""<div class="crumb"><a href="/">ADR Scan</a> › <a href="/produkte/">Produkte</a> › {E(name)}</div>
<h1>{E(name)}{' – UN ' + un if un else ''}</h1>
<p><span class="tag {tagcls}">{'ADR-frei' if adr_free else 'BK ' + str(bk)}</span></p>
<p class="lead">{E(BKTXT.get(bk, ''))}.</p>
{rows}
<p><a class="cta" href="/">Beförderungspapier mit ADR Scan erstellen →</a><br><span class="note">Gratis, im Browser, ohne Installation. Punkte werden automatisch berechnet.</span></p>
{('<h2>Häufige Fragen</h2>' + faq_html) if faq else ''}
<p class="note">Angaben nach bestem Wissen, ohne Gewähr. Massgebend ist das Sicherheitsdatenblatt des Herstellers (Abschnitt 14) und das ADR/SDR.</p>"""
    urls.append(page(f"produkte/{s}", title, desc, body, jsonld))
    cards.append((bk, f'<a href="/produkte/{s}/"><span class="tag {tagcls}">{"ADR-frei" if adr_free else "BK " + str(bk)}</span> <b>{E(name)}</b><small>{"UN " + un if un else "kein Gefahrgut"}</small></a>'))

# Übersicht
groups = [(2, "Beförderungskategorie 2 (Faktor 3, bis 333 kg/L)"), (3, "Beförderungskategorie 3 (Faktor 1, bis 1000 kg/L)"),
          (1, "Beförderungskategorie 1 (Faktor 50, bis 20 kg/L)"), (4, "Kein Gefahrgut / ADR-frei")]
body = """<div class="crumb"><a href="/">ADR Scan</a> › Produkte</div>
<h1>Gefahrgut-Produkte: UN-Nummer, Beförderungskategorie und Freimenge</h1>
<p class="lead">Häufige Produkte aus Bau, Handwerk, Gartenbau und Werkhof – mit der richtigen Angabe fürs Beförderungspapier und der Freimenge nach der 1000-Punkte-Regel (ADR 1.1.3.6).</p>
<p><a class="cta" href="/">App öffnen und Papier erstellen →</a></p>"""
for bk, label in groups:
    cs = [c for b, c in cards if b == bk]
    if cs: body += f"<h2>{E(label)}</h2><div class='grid'>{''.join(cs)}</div>"
urls.insert(0, page("produkte", "Gefahrgut-Produkte mit UN-Nummer und Freimenge (ADR 1.1.3.6) – ADR Scan",
                    "Diesel, Benzin, Propan, Acetylen, Farben, Säuren und mehr: UN-Nummer, Beförderungskategorie und Freimenge nach der 1000-Punkte-Regel – übersichtlich und gratis.", body))

# 1000-Punkte-Regel mit Rechner
lite = [{"n": p["n"], "bk": p["bk"], "f": p["f"] or 0, "u": unit(p)} for p in data if p["bk"] != 4]
body = f"""<div class="crumb"><a href="/">ADR Scan</a> › 1000-Punkte-Regel</div>
<h1>1000-Punkte-Regel (ADR 1.1.3.6) einfach erklärt – mit Rechner</h1>
<p class="lead">Wer gefährliche Güter in kleinen Mengen transportiert, ist von vielen ADR-Pflichten befreit, solange die Ladung höchstens 1000 Punkte ergibt.</p>
<div class="card"><h2 style="margin-top:0">So wird gerechnet</h2>
<p>Menge (in kg oder Liter) × Faktor der Beförderungskategorie = Punkte. Die Punkte aller Produkte werden zusammengezählt.</p>
<table><tr><th>Beförderungskategorie 1</th><td>Faktor 50 → max. 20 kg/L</td></tr>
<tr><th>Beförderungskategorie 2</th><td>Faktor 3 → max. 333 kg/L</td></tr>
<tr><th>Beförderungskategorie 3</th><td>Faktor 1 → max. 1000 kg/L</td></tr>
<tr><th>Beförderungskategorie 4</th><td>Faktor 0 → zählt nicht</td></tr>
<tr><th>Beförderungskategorie 0</th><td>keine Freistellung möglich</td></tr></table>
<p><b>Beispiel:</b> 100 L Diesel (BK 3) = 100 Punkte, plus 2 Propanflaschen à 33 kg (BK 2) = 66 × 3 = 198 Punkte. Total 298 Punkte → unter 1000, also freigestellt.</p></div>
<div class="card"><h2 style="margin-top:0">Rechner</h2>
<div id="rows"></div>
<p><button onclick="add()" style="font:inherit;padding:10px 14px;border-radius:10px;border:0;background:var(--bg);font-weight:700">+ Produkt</button></p>
<p style="font-size:22px"><b id="tot">0</b> von 1000 Punkten <span id="st"></span></p>
<p class="note">Für das fertige Beförderungspapier als PDF: <a href="/">ADR Scan öffnen</a>.</p></div>
<h2>Was gilt trotz Freistellung?</h2>
<p>Auch unter 1000 Punkten müssen u. a. ein Beförderungspapier mitgeführt, die Versandstücke richtig verpackt, gekennzeichnet und gesichert und ein Feuerlöscher (mind. 2 kg) dabei sein. Im Beförderungspapier steht bei Anwendung von 1.1.3.6 die Gesamtmenge je Beförderungskategorie.</p>
<p><a class="cta" href="/">Beförderungspapier erstellen →</a></p>
<p><a href="/produkte/">Alle Produkte mit UN-Nummer und Freimenge →</a></p>
<script>
const P={json.dumps(lite, ensure_ascii=False)};
function add(){{const d=document.createElement('div');d.style.cssText='display:flex;gap:8px;margin:6px 0;flex-wrap:wrap';
d.innerHTML='<select style="flex:1;min-width:200px">'+P.map((p,i)=>'<option value="'+i+'">'+p.n+' (BK '+p.bk+')</option>').join('')+'</select><input type="number" min="0" value="0" style="width:110px"><span class="u" style="align-self:center"></span>';
d.querySelectorAll('select,input').forEach(e=>e.oninput=calc);document.getElementById('rows').appendChild(d);calc();}}
function calc(){{let t=0;document.querySelectorAll('#rows>div').forEach(d=>{{const p=P[d.querySelector('select').value];d.querySelector('.u').textContent=p.u;t+=(parseFloat(d.querySelector('input').value)||0)*p.f;}});
document.getElementById('tot').textContent=Math.round(t*100)/100;const s=document.getElementById('st');s.textContent=t<=1000?'✓ freigestellt':'✗ über 1000 – volle ADR-Pflichten';s.style.color=t<=1000?'#12a150':'#d93025';}}
add();
</script>"""
jsonld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": "Was ist die 1000-Punkte-Regel im ADR?", "acceptedAnswer": {"@type": "Answer", "text": "Nach ADR 1.1.3.6 sind Beförderungen von gefährlichen Gütern in Versandstücken von vielen Pflichten befreit, wenn die Summe aus Menge × Faktor der Beförderungskategorie höchstens 1000 Punkte ergibt."}},
    {"@type": "Question", "name": "Welche Faktoren gelten?", "acceptedAnswer": {"@type": "Answer", "text": "Beförderungskategorie 1: Faktor 50, Kategorie 2: Faktor 3, Kategorie 3: Faktor 1, Kategorie 4: Faktor 0. Für Kategorie 0 ist keine Freistellung möglich."}}]}
urls.insert(1, page("1000-punkte-regel", "1000-Punkte-Regel ADR 1.1.3.6 einfach erklärt + Rechner – ADR Scan",
                    "Wie die 1000-Punkte-Regel (ADR/SDR 1.1.3.6) funktioniert: Faktoren je Beförderungskategorie, Beispiele und ein gratis Online-Rechner für gemischte Ladungen.", body, jsonld))

# ===================== Ratgeber-Seiten (für Google) =====================
FAQ = lambda qa: {"@context": "https://schema.org", "@type": "FAQPage",
    "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}
def faqhtml(qa): return "<h2>Häufige Fragen</h2>" + "".join(f"<h3>{E(q)}</h3><p>{E(a)}</p>" for q, a in qa)
CTA = '<p><a class="cta" href="/?src=ratgeber">Beförderungspapier mit ADR Scan erstellen →</a><br><span class="note">Gratis, im Browser, ohne Installation. Punkte werden automatisch berechnet.</span></p>'
DISCL = '<p class="note">Angaben nach bestem Wissen, ohne Gewähr. Massgebend sind das ADR/SDR, das Sicherheitsdatenblatt des Herstellers (Abschnitt 14) und im Zweifel die Gefahrgutbeauftragte Person.</p>'
def crumb(t): return f'<div class="crumb"><a href="/">ADR Scan</a> › <a href="/ratgeber/">Ratgeber</a> › {E(t)}</div>'
guides = []

# --- 1. Beförderungspapier ---
qa = [("Braucht es unter 1000 Punkten ein Beförderungspapier?",
       "Ja. Auch wenn die Ladung nach ADR 1.1.3.6 unter 1000 Punkten bleibt, muss ein Beförderungspapier mitgeführt werden. Darin steht zusätzlich die Gesamtmenge je Beförderungskategorie und der berechnete Wert (die Punkte)."),
      ("Kann der Lieferschein das Beförderungspapier sein?",
       "Ja, wenn er alle vorgeschriebenen Angaben enthält: UN-Nummer, offizielle Benennung, Gefahrzettel, Verpackungsgruppe, Tunnelcode, Anzahl und Art der Versandstücke, Menge, Absender und Empfänger. Fehlt der Gefahrguthinweis, reicht ein normaler Lieferschein nicht."),
      ("Muss das Papier ausgedruckt sein?",
       "Das Beförderungspapier muss während der Fahrt mitgeführt und bei einer Kontrolle vorgezeigt werden können. Am sichersten ist ein ausgedrucktes Exemplar im Fahrzeug.")]
body = crumb("Beförderungspapier") + f"""
<h1>Beförderungspapier für Gefahrgut erstellen – Inhalt, Muster und Vorlage</h1>
<p class="lead">Wer Diesel, Gasflaschen, Farben oder Chemikalien auf die Baustelle fährt, braucht ein Beförderungspapier – auch bei kleinen Mengen unter der 1000-Punkte-Grenze. Hier steht, was hineingehört und wie es aussieht.</p>
<div class="card"><h2 style="margin-top:0">Wann braucht es ein Beförderungspapier?</h2>
<p>Immer wenn gefährliche Güter nach ADR/SDR transportiert werden – auch wenn die Ladung nach der <a href="/1000-punkte-regel/">1000-Punkte-Regel (ADR 1.1.3.6)</a> von vielen Pflichten befreit ist. Ausnahmen sind zum Beispiel Privatpersonen, die <a href="/ratgeber/handwerkerregelung/">Handwerkerregelung</a> und Güter in begrenzten Mengen («LQ», schwarz-weisse Raute).</p></div>
<div class="card"><h2 style="margin-top:0">Diese Angaben gehören hinein</h2>
<table>
<tr><th>1</th><td><b>UN-Nummer</b> mit vorangestelltem «UN», z. B. UN 1202</td></tr>
<tr><th>2</th><td><b>Offizielle Benennung</b>, z. B. DIESELKRAFTSTOFF</td></tr>
<tr><th>3</th><td><b>Gefahrzettel</b> (Klasse), z. B. 3 oder 2.1</td></tr>
<tr><th>4</th><td><b>Verpackungsgruppe</b>, falls zugeordnet, z. B. VG III</td></tr>
<tr><th>5</th><td><b>Tunnelbeschränkungscode</b> in Klammern, z. B. (D/E)</td></tr>
<tr><th>6</th><td><b>Anzahl und Art der Versandstücke</b>, z. B. 2 Kanister</td></tr>
<tr><th>7</th><td><b>Gesamtmenge</b> je Eintrag in Liter oder kg</td></tr>
<tr><th>8</th><td><b>Absender</b> und <b>Empfänger</b> mit Name und Adresse</td></tr>
<tr><th>9</th><td>Bei 1.1.3.6: <b>Gesamtmenge und berechneter Wert je Beförderungskategorie</b></td></tr>
</table></div>
<div class="card"><h2 style="margin-top:0">Muster</h2>
<p><b>Absender:</b> Muster Bau AG, Werkhof, Industriestrasse 1, 9000 St. Gallen<br><b>Empfänger:</b> Baustelle Hauptstrasse 12, 9100 Herisau</p>
<table>
<tr><th>UN 1202 DIESELKRAFTSTOFF, 3, VG III, (D/E)</th><td>2 Kanister, 40 L</td></tr>
<tr><th>UN 1965 KOHLENWASSERSTOFFGAS, GEMISCH, VERFLÜSSIGT, N.A.G. (PROPAN), 2.1, (B/D)</th><td>2 Gasflaschen, 21 kg</td></tr>
<tr><th>Beförderungskategorie 2</th><td>21 kg × 3 = 63 Punkte</td></tr>
<tr><th>Beförderungskategorie 3</th><td>40 L × 1 = 40 Punkte</td></tr>
<tr><th>Total</th><td><b>103 von 1000 Punkten</b></td></tr>
</table></div>
<h2>Die häufigsten Fehler</h2>
<p>Ein Lieferschein ohne Gefahrguthinweis, falsche oder fehlende UN-Nummern, Bruttogewicht statt Nettofüllmenge bei Gasflaschen, und vergessene Punkte bei gemischten Ladungen. Ausserdem fehlt oft der vorgeschriebene Feuerlöscher (mind. 2 kg) im Fahrzeug.</p>
{CTA}
<p>Mehr: <a href="/ratgeber/diesel-benzin-transportieren/">Diesel und Benzin transportieren</a> · <a href="/ratgeber/gasflaschen-transportieren/">Gasflaschen transportieren</a> · <a href="/produkte/">Alle Produkte mit UN-Nummer</a></p>
{faqhtml(qa)}{DISCL}"""
guides.append(("befoerderungspapier", "Beförderungspapier",
    "Beförderungspapier Gefahrgut: Inhalt, Muster & Vorlage (ADR 1.1.3.6) – ADR Scan",
    "Was ins Beförderungspapier für Gefahrgut gehört – mit Muster für Kleinmengen nach der 1000-Punkte-Regel (ADR/SDR 1.1.3.6). Gratis Vorlage als App.",
    "Was hineingehört, Muster, häufige Fehler", body, FAQ(qa)))

# --- 2. Handwerkerregelung ---
qa = [("Was ist die Handwerkerregelung im ADR?",
       "Nach ADR 1.1.3.1 c sind Unternehmen vom ADR freigestellt, wenn sie gefährliche Güter im Zusammenhang mit ihrer Haupttätigkeit mitführen, z. B. für eine Baustelle oder für Reparatur- und Wartungsarbeiten. Je Verpackung höchstens 450 Liter, und die Höchstmengen nach 1.1.3.6 dürfen nicht überschritten werden."),
      ("Gilt die Handwerkerregelung für Lieferungen vom Werkhof auf Baustellen?",
       "Nein. Versorgungsfahrten – zum Beispiel mehrere Baustellen beliefern, Lager auffüllen oder Material nachliefern – fallen nicht unter die Handwerkerregelung. Dafür gelten die normalen Regeln, bei kleinen Mengen also die 1000-Punkte-Regel mit Beförderungspapier."),
      ("Brauche ich bei der Handwerkerregelung ein Beförderungspapier?",
       "Nein, wenn die Bedingungen der Handwerkerregelung erfüllt sind, ist die Fahrt vom ADR freigestellt und es braucht kein Beförderungspapier. Die Ladung muss trotzdem gesichert sein und darf nicht auslaufen können.")]
body = crumb("Handwerkerregelung") + f"""
<h1>Handwerkerregelung (ADR 1.1.3.1 c) einfach erklärt</h1>
<p class="lead">Viele Handwerker dürfen kleine Mengen Gefahrgut ganz ohne ADR-Pflichten mitnehmen. Aber nicht jede Fahrt zählt dazu – vor allem Versorgungsfahrten vom Werkhof auf Baustellen nicht.</p>
<div class="card"><h2 style="margin-top:0">Wann gilt die Handwerkerregelung?</h2>
<p>Ein Unternehmen nimmt gefährliche Güter <b>für die eigene Arbeit</b> mit – zum Beispiel für eine Baustelle im Hoch- oder Tiefbau, für Messungen, Reparatur- oder Wartungsarbeiten. Dann gelten diese Bedingungen:</p>
<table>
<tr><th>Menge je Verpackung</th><td>höchstens 450 Liter</td></tr>
<tr><th>Menge pro Fahrzeug</th><td>höchstens die Höchstmengen nach <a href="/1000-punkte-regel/">1.1.3.6</a> (1000 Punkte)</td></tr>
<tr><th>Sicherheit</th><td>Massnahmen gegen das Auslaufen unter normalen Bedingungen</td></tr>
<tr><th>Üblich</th><td>der Tagesbedarf für den Einsatzort</td></tr>
</table>
<p><b>Beispiele:</b> Ein Maler nimmt Farben und Verdünner für seinen Auftrag mit. Ein Sanitär nimmt die Propanflasche für den Lötbrenner mit. Eine Reinigungsfirma nimmt die Putzmittel für den Einsatz mit.</p></div>
<div class="card"><h2 style="margin-top:0">Wann gilt sie nicht?</h2>
<p><b>Versorgungsfahrten</b> fallen nicht unter die Handwerkerregelung. Dazu gehören:</p>
<p>• Mehrere Baustellen vom Werkhof aus mit Diesel, Gas oder Chemie beliefern<br>
• Material nachliefern lassen, wenn es auf der Baustelle ausgeht<br>
• Lager auffüllen oder Material zwischen Standorten verschieben<br>
• Andere Firmen beliefern</p>
<p>Für diese Fahrten gilt das ADR – bei kleinen Mengen die <a href="/1000-punkte-regel/">1000-Punkte-Regel</a>, und es braucht ein <a href="/ratgeber/befoerderungspapier/">Beförderungspapier</a>.</p></div>
{CTA}
{faqhtml(qa)}{DISCL}"""
guides.append(("handwerkerregelung", "Handwerkerregelung",
    "Handwerkerregelung ADR 1.1.3.1 c: Wann ohne Beförderungspapier? – ADR Scan",
    "Handwerkerregelung (ADR/SDR 1.1.3.1 c) einfach erklärt: 450 Liter je Verpackung, Tagesbedarf – und warum Versorgungsfahrten vom Werkhof nicht dazugehören.",
    "Wann Handwerker ohne ADR fahren dürfen – und wann nicht", body, FAQ(qa)))

# --- 3. Diesel und Benzin ---
qa = [("Wie viel Diesel darf ich ohne volle ADR-Pflichten transportieren?",
       "Diesel (UN 1202) ist Beförderungskategorie 3 mit Faktor 1. In Versandstücken wie Kanistern, Fässern oder IBC sind bis 1000 Liter nach der 1000-Punkte-Regel (ADR 1.1.3.6) freigestellt, wenn nichts anderes geladen ist."),
      ("Wie viel Benzin darf ich transportieren?",
       "Benzin (UN 1203) ist Beförderungskategorie 2 mit Faktor 3. Allein sind bis 333 Liter in Versandstücken freigestellt. Gemischt mit anderen Produkten werden die Punkte zusammengezählt."),
      ("Gilt die 1000-Punkte-Regel auch für Tanks?",
       "Nein. Die Freistellung nach 1.1.3.6 gilt nur für Versandstücke wie Kanister, Fässer oder IBC, nicht für Tanks oder lose Schüttung.")]
body = crumb("Diesel und Benzin") + f"""
<h1>Diesel und Benzin auf die Baustelle transportieren – wie viel ist erlaubt?</h1>
<p class="lead">Treibstoff für Maschinen und Geräte ist das häufigste Gefahrgut auf dem Bau. So rechnest du, wie viel ohne volle ADR-Pflichten geht.</p>
<div class="card"><h2 style="margin-top:0">Die wichtigsten Zahlen</h2>
<table>
<tr><th>Diesel / Heizöl (UN 1202)</th><td>BK 3, Faktor 1 → <b>bis 1000 L</b></td></tr>
<tr><th>Benzin (UN 1203)</th><td>BK 2, Faktor 3 → <b>bis 333 L</b></td></tr>
<tr><th>Gerätebenzin / Alkylat (UN 1203)</th><td>BK 2, Faktor 3 → <b>bis 333 L</b></td></tr>
</table>
<p class="note">Gilt nur für Versandstücke (Kanister, Fässer, IBC), nicht für Tanks.</p></div>
<div class="card"><h2 style="margin-top:0">Beispiel gemischte Ladung</h2>
<table>
<tr><th>6 Kanister Diesel à 20 L = 120 L</th><td>120 × 1 = 120 Punkte</td></tr>
<tr><th>4 Kanister Gerätebenzin à 5 L = 20 L</th><td>20 × 3 = 60 Punkte</td></tr>
<tr><th>Total</th><td><b>180 von 1000 Punkten → freigestellt</b></td></tr>
</table>
<p>Trotzdem nötig: <a href="/ratgeber/befoerderungspapier/">Beförderungspapier</a>, zugelassene (UN-geprüfte) und gekennzeichnete Kanister, Ladungssicherung und ein Feuerlöscher (mind. 2 kg).</p></div>
<p>Rechne deine eigene Ladung mit dem <a href="/1000-punkte-regel/">1000-Punkte-Rechner</a> oder sieh dir die Produktseiten an: <a href="/produkte/diesel/">Diesel</a>, <a href="/produkte/benzin/">Benzin</a>.</p>
{CTA}
{faqhtml(qa)}{DISCL}"""
guides.append(("diesel-benzin-transportieren", "Diesel und Benzin transportieren",
    "Diesel & Benzin transportieren: Wie viel Liter ohne ADR? (1000-Punkte-Regel) – ADR Scan",
    "Diesel bis 1000 L, Benzin bis 333 L: Wie viel Treibstoff du in Kanistern auf die Baustelle fahren darfst – mit Beispiel und Rechner nach ADR/SDR 1.1.3.6.",
    "Freimengen in Liter, Beispiel, was trotzdem nötig ist", body, FAQ(qa)))

# --- 4. Gasflaschen ---
qa = [("Wie viele Propanflaschen darf ich ohne volle ADR-Pflichten transportieren?",
       "Propan (UN 1965) ist Beförderungskategorie 2 mit Faktor 3. Freigestellt sind bis 333 kg Nettofüllmasse, wenn nichts anderes geladen ist – das sind zum Beispiel 31 Flaschen à 10,5 kg oder 10 Flaschen à 33 kg."),
      ("Zählt bei Gasflaschen das Gewicht der Flasche?",
       "Nein. Bei verflüssigten Gasen wie Propan und bei Acetylen zählt die Nettofüllmasse in kg (steht auf der Flasche), nicht das Gesamtgewicht. Bei verdichteten Gasen wie Sauerstoff zählt der Fassungsraum (Wasserinhalt) der Flasche in Litern."),
      ("Wie werden Sauerstoffflaschen gerechnet?",
       "Sauerstoff, verdichtet (UN 1072), ist Beförderungskategorie 3 mit Faktor 1. Gezählt wird der Fassungsraum in Litern: eine 50-Liter-Flasche ergibt 50 Punkte.")]
body = crumb("Gasflaschen") + f"""
<h1>Gasflaschen transportieren: Propan, Acetylen, Sauerstoff</h1>
<p class="lead">Bei Gasflaschen wird oft falsch gerechnet: Es zählt nicht das Gewicht der Flasche, sondern die Füllmenge oder der Fassungsraum.</p>
<div class="card"><h2 style="margin-top:0">So wird gerechnet</h2>
<table>
<tr><th>Propan (UN 1965)</th><td>BK 2, Faktor 3 – Nettofüllmasse in kg → <b>bis 333 kg</b></td></tr>
<tr><th>Acetylen (UN 1001)</th><td>BK 2, Faktor 3 – Nettofüllmasse Acetylen in kg → <b>bis 333 kg</b></td></tr>
<tr><th>Sauerstoff (UN 1072)</th><td>BK 3, Faktor 1 – Fassungsraum in Liter → <b>bis 1000 L</b></td></tr>
</table></div>
<div class="card"><h2 style="margin-top:0">Wie viele Flaschen sind das?</h2>
<table>
<tr><th>Propan 10,5 kg</th><td>höchstens 31 Flaschen</td></tr>
<tr><th>Propan 33 kg</th><td>höchstens 10 Flaschen</td></tr>
<tr><th>Sauerstoff 50-L-Flasche</th><td>höchstens 20 Flaschen</td></tr>
</table>
<p class="note">Gilt, wenn nichts anderes geladen ist. Bei gemischten Ladungen die Punkte zusammenzählen.</p></div>
<h2>Worauf du beim Transport achten musst</h2>
<p>Flaschen gegen Umfallen und Verrutschen sichern, Ventile schliessen und mit Schutzkappe schützen, möglichst in offenen oder gut belüfteten Fahrzeugen transportieren und nach der Fahrt nicht im Fahrzeug lassen. Dazu gehören ein <a href="/ratgeber/befoerderungspapier/">Beförderungspapier</a> und ein Feuerlöscher (mind. 2 kg).</p>
<p>Produktseiten: <a href="/produkte/propan/">Propan</a> · <a href="/produkte/acetylen/">Acetylen</a> · <a href="/produkte/sauerstoff/">Sauerstoff</a> · <a href="/1000-punkte-regel/">1000-Punkte-Rechner</a></p>
{CTA}
{faqhtml(qa)}{DISCL}"""
guides.append(("gasflaschen-transportieren", "Gasflaschen transportieren",
    "Gasflaschen transportieren: Propan, Acetylen, Sauerstoff nach ADR – ADR Scan",
    "Wie viele Propan-, Acetylen- und Sauerstoffflaschen ohne volle ADR-Pflichten? Nettofüllmasse vs. Fassungsraum, Beispiele und Tipps zur Ladungssicherung.",
    "Propan, Acetylen, Sauerstoff richtig rechnen", body, FAQ(qa)))

ratgeber_urls = []
for slug_, short, title, desc, teaser, body, jl in guides:
    ratgeber_urls.append(page(f"ratgeber/{slug_}", title, desc, body, jl))
idx = """<div class="crumb"><a href="/">ADR Scan</a> › Ratgeber</div>
<h1>Ratgeber Gefahrgut auf der Baustelle</h1>
<p class="lead">Kurz und verständlich: was beim Transport von Diesel, Gasflaschen und Chemie auf Baustellen gilt – nach ADR/SDR.</p>
<div class="grid">""" + "".join(f'<a href="/ratgeber/{s}/"><b>{E(sh)}</b><small>{E(te)}</small></a>' for s, sh, ti, de, te, b, j in guides) + \
"""<a href="/1000-punkte-regel/"><b>1000-Punkte-Regel</b><small>Erklärung und Online-Rechner</small></a>
<a href="/produkte/"><b>Produkte</b><small>UN-Nummer und Freimenge von 75 Produkten</small></a></div>""" + CTA
urls[2:2] = [page("ratgeber", "Ratgeber Gefahrgut auf der Baustelle (ADR/SDR) – ADR Scan",
    "Beförderungspapier, Handwerkerregelung, Diesel und Gasflaschen transportieren: verständliche Ratgeber zum Gefahrgut auf Schweizer Baustellen.", idx)] + ratgeber_urls

# Sitemap + robots
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
      f"<url><loc>{SITE}/</loc><lastmod>{TODAY}</lastmod><priority>1.0</priority></url>"]
sm += [f"<url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>" for u in urls]
sm.append("</urlset>")
open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(sm) + "\n")
open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\nDisallow: /supabase/\nDisallow: /tools/\n\nSitemap: {SITE}/sitemap.xml\n")
print(len(urls), "Seiten erzeugt")
