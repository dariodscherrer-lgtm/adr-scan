# ADR Scan

App für die Arbeiter: Gefahrgut-Gebinde scannen → Beförderungspapier (ADR 1.1.3.6) wird automatisch erstellt.
Grundlage: Gefahrenstoffliste von Ralf (Stand 03.09.2026).

## Dateien

Alle Dateien liegen direkt im Hauptordner (keine Unterordner):

| Datei | Inhalt |
|---|---|
| `index.html` | Aufbau der App (Bildschirme, Knöpfe) |
| `style.css` | Design (Farben, Abstände) – Farben oben in `:root` |
| `app.js` | Logik: Scannen, Rechnen, Papier, Etiketten |
| `demo.js` | Produktliste aus dem Excel |
| `qrcode.js`, `html5-qrcode.min.js` | Fremd-Bibliotheken (QR-Generator, Scanner) – nicht ändern |
| `sw.js` | Offline-Funktion |
| `manifest.webmanifest`, `icon-*.png`, `apple-touch-icon.png` | App-Symbol und Name für den Home-Bildschirm |

**Online:** https://dariodscherrer-lgtm.github.io/adr-scan/

## Starten in VS Code

1. Ordner öffnen: *Datei → Ordner öffnen → adr-scan*
2. Erweiterung **Live Server** installieren (VS Code schlägt sie automatisch vor)
3. Rechtsklick auf `index.html` → **Open with Live Server**
4. Läuft auf `http://localhost:5500` – Änderungen werden beim Speichern sofort neu geladen

Tipp: Im Browser `F12` → Handy-Symbol (Device Toolbar) zeigt die App in Handy-Grösse.
Die Kamera funktioniert auf `localhost` mit der Laptop-Webcam.

## Auf die Handys bringen (GitHub Pages)

Die Handy-Kamera geht nur über **https** – deshalb über GitHub Pages:

```powershell
git init
git add .
git commit -m "ADR Scan"
git branch -M main
git remote add origin https://github.com/dariodscherrer-lgtm/adr-scan.git
git push -u origin main
```

Dann auf GitHub: *Settings → Pages → Branch `main` → Save*.
Link: `https://dariodscherrer-lgtm.github.io/adr-scan/` → auf dem Handy «Zum Home-Bildschirm».

**Nach jeder Änderung:** in `sw.js` die `VERSION` erhöhen (z.B. `adr-scan-v5`), dann committen und pushen.

## Rechenlogik (wie Excel)

- Gesamt-Netto kg = Anzahl × kg je Gebinde
- ADR-Menge: Liter = Netto ÷ Dichte · kg-Produkte = Netto · «Manuell Liter» = Anzahl × Liter je Gebinde
- Punkte = ADR-Menge × Faktor (BK 1 = 50, BK 2 = 3, BK 3 = 1, BK 4 = 0)
- ≤ 1000 Punkte → Freistellung nach 1.1.3.6 möglich; BK 4 kommt nicht aufs Papier

## Sprachen

- Die App startet automatisch in der Sprache des Handys (Deutsch, Französisch, Italienisch, Englisch). In den Einstellungen kann man die Sprache fest wählen.
- Die Sprache des Beförderungspapiers ist separat: Standard in den Einstellungen, pro Transport im Feld «Sprache Beförderungspapier» änderbar, auch zweisprachig (z. B. Deutsch + Français).
- Alle Texte stehen in `i18n.js`. ADR-Beschreibungen in anderen Sprachen können in `demo.js` als `adr_fr`, `adr_it`, `adr_en` ergänzt werden; fehlen sie, wird die deutsche Beschreibung gedruckt.

## Login & Firmen (Supabase)

- Datenbank: Supabase-Projekt `adr-scan` (Region Zürich). Verbindung in `config.js`, Datenbank-Struktur in `supabase/schema.sql`.
- **Super-Admin** (Dario): legt Firmen an (Menü → Super-Admin → Neue Firma) und bekommt einen Admin-Link.
- **Firmen-Admin**: meldet sich mit E-Mail + Passwort an, lädt Arbeiter ein, importiert/exportiert die Produktliste als Excel, sieht Mitarbeiter und Archiv.
- **Arbeiter**: öffnen einmal den Einladungslink und geben ihren Namen ein – kein Passwort nötig.
- Ohne Login: Demo mit Beispielprodukten (`demo.js`).
- Jede Firma sieht nur ihre eigenen Daten (Row Level Security in der Datenbank).
