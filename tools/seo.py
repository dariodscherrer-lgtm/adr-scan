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
<nav><a href="/produkte/">Produkte</a><a href="/1000-punkte-regel/">1000-Punkte-Regel</a><a href="/">App öffnen</a></nav></div></header>
<main>{body}</main>
<footer>ADR Scan · Beförderungspapier für Gefahrgut in Kleinmengen (ADR/SDR 1.1.3.6) ·
<a href="/produkte/">Alle Produkte</a> · <a href="/1000-punkte-regel/">1000-Punkte-Regel</a><br>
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

# Sitemap + robots
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
      f"<url><loc>{SITE}/</loc><lastmod>{TODAY}</lastmod><priority>1.0</priority></url>"]
sm += [f"<url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>" for u in urls]
sm.append("</urlset>")
open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(sm) + "\n")
open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\nDisallow: /supabase/\nDisallow: /tools/\n\nSitemap: {SITE}/sitemap.xml\n")
print(len(urls), "Seiten erzeugt")
