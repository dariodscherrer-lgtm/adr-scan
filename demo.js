// Demo-Produkte für die Ansicht ohne Login (keine Firmendaten).
// Felder: n=Produkt, bk=Beförderungskategorie, f=Faktor 1.1.3.6, basis=Liter/kg, d=Dichte kg/L,
//         kg=Standard-Netto je Gebinde, vp=Verpackung, frei=Freigabe, adr=ADR-Beschreibung,
//         modus=Mengenmodus, max=Max. je Verpackung, hinweis, geb/geb2=Gebinde, adr_fr/adr_it/adr_en
const DEMO_PRODUCTS = [
  {"n": "Diesel", "bk": 3, "f": 1, "basis": "Liter", "vp": "Kanister", "frei": "JA", "modus": "Manuell Liter",
   "adr": "UN 1202 DIESELKRAFTSTOFF, 3, VG III, (D/E)", "adr_fr": "UN 1202 CARBURANT DIESEL, 3, GE III, (D/E)",
   "adr_it": "UN 1202 CARBURANTE DIESEL, 3, GI III, (D/E)", "adr_en": "UN 1202 DIESEL FUEL, 3, PG III, (D/E)", "geb": "20 L Kanister"},
  {"n": "Benzin", "bk": 2, "f": 3, "basis": "Liter", "vp": "Kanister", "frei": "JA", "modus": "Manuell Liter",
   "adr": "UN 1203 BENZIN, 3, VG II, (D/E)", "adr_fr": "UN 1203 ESSENCE, 3, GE II, (D/E)",
   "adr_it": "UN 1203 BENZINA, 3, GI II, (D/E)", "adr_en": "UN 1203 PETROL, 3, PG II, (D/E)", "geb": "5 L / 20 L Kanister"},
  {"n": "Propan 10.5 kg Flasche", "bk": 2, "f": 3, "basis": "kg", "kg": 10.5, "vp": "Gasflasche", "frei": "JA", "modus": "kg netto",
   "adr": "UN 1965 KOHLENWASSERSTOFFGAS, GEMISCH, VERFLÜSSIGT, N.A.G. (PROPAN), 2.1, (B/D)",
   "hinweis": "ADR-Menge = Nettofüllmasse, nicht Gesamtgewicht der Flasche", "geb": "10.5 kg Gasflasche"},
  {"n": "Dispersionsfarbe (wasserbasiert)", "bk": 4, "f": 0, "basis": "kg", "kg": 12.5, "vp": "Eimer", "frei": "JA", "modus": "Gewicht kg",
   "adr": "", "hinweis": "Nicht ADR-pflichtig gemäss Sicherheitsdatenblatt", "geb": "12.5 kg Eimer"}
];
