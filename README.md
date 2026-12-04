# ADR Scan

App für die Arbeiter: Gefahrgut-Gebinde scannen → Beförderungspapier (ADR 1.1.3.6) wird automatisch erstellt.
Grundlage: Gefahrenstoffliste von Ralf (Stand 03.09.2026).

## Ordner

| Datei | Inhalt |
|---|---|
| `index.html` | Aufbau der App (Bildschirme, Knöpfe) |
| `style.css` | Design (Farben, Abstände) – Farben oben in `:root` |
| `app.js` | Logik: Scannen, Rechnen, Papier, Etiketten |
| `data/produkte.js` | Produktliste aus dem Excel |
| `lib/` | Fremd-Bibliotheken (Scanner `html5-qrcode`, QR-Generator) – nicht ändern |
| `sw.js` | Offline-Funktion |
| `tools/excel-zu-produkte.py` | Neue Excel-Liste → `data/produkte.js` |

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
git remote add origin https://github.com/DEINNAME/adr-scan.git
git push -u origin main
```

Dann auf GitHub: *Settings → Pages → Branch `main` → Save*.
Link: `https://DEINNAME.github.io/adr-scan/` → auf dem Handy «Zum Home-Bildschirm».

**Nach jeder Änderung:** in `sw.js` die `VERSION` erhöhen (z.B. `adr-scan-v4`), dann committen und pushen.

## Rechenlogik (wie Excel)

- Gesamt-Netto kg = Anzahl × kg je Gebinde
- ADR-Menge: Liter = Netto ÷ Dichte · kg-Produkte = Netto · «Manuell Liter» = Anzahl × Liter je Gebinde
- Punkte = ADR-Menge × Faktor (BK 1 = 50, BK 2 = 3, BK 3 = 1, BK 4 = 0)
- ≤ 1000 Punkte → Freistellung nach 1.1.3.6 möglich; BK 4 kommt nicht aufs Papier
