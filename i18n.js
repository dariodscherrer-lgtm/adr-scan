// ADR Scan – Übersetzungen
// Jede Zeile: Schlüssel: [Deutsch, Français, Italiano, English]
// {x} wird durch Werte ersetzt. Neue Sprache = neue Spalte + Eintrag in LANGS.
const LANGS = ['de', 'fr', 'it', 'en'];
const LANG_NAMES = { de: 'Deutsch', fr: 'Français', it: 'Italiano', en: 'English' };
const LOCALES = { de: 'de-CH', fr: 'fr-CH', it: 'it-CH', en: 'en-GB' };

const I18N = {
  // Kopf, Hauptseite
  sub:            ['Beförderungspapier · KIBAG', 'Document de transport · KIBAG', 'Documento di trasporto · KIBAG', 'Transport document · KIBAG'],
  load:           ['Ladung', 'Chargement', 'Carico', 'Load'],
  transport:      ['Transport', 'Transport', 'Trasporto', 'Transport'],
  vehicle:        ['Fahrzeug', 'Véhicule', 'Veicolo', 'Vehicle'],
  date:           ['Datum', 'Date', 'Data', 'Date'],
  place:          ['Lade-/Entladeort', 'Lieu de chargement/déchargement', 'Luogo di carico/scarico', 'Place of loading/unloading'],
  placePh:        ['Baustelle, Ort', 'Chantier, lieu', 'Cantiere, luogo', 'Site, town'],
  paperLang:      ['Sprache Beförderungspapier', 'Langue du document de transport', 'Lingua del documento di trasporto', 'Transport document language'],
  newTransport:   ['Neuer Transport', 'Nouveau transport', 'Nuovo trasporto', 'New transport'],
  search:         ['Suchen', 'Chercher', 'Cerca', 'Search'],
  scan:           ['Scannen', 'Scanner', 'Scansiona', 'Scan'],
  paper:          ['Papier', 'Document', 'Documento', 'Document'],
  of1000:         ['von 1000 Pkt.', 'sur 1000 pts', 'di 1000 pt.', 'of 1000 pts'],
  g1:             ['1 Gebinde', '1 emballage', '1 collo', '1 package'],
  gN:             ['{n} Gebinde', '{n} emballages', '{n} colli', '{n} packages'],
  p1:             ['1 Produkt', '1 produit', '1 prodotto', '1 product'],
  pN:             ['{n} Produkte', '{n} produits', '{n} prodotti', '{n} products'],
  emptyT:         ['Noch keine Gebinde', 'Aucun emballage', 'Ancora nessun collo', 'No packages yet'],
  emptyS:         ['Scanne den QR-Code am Regal oder den Strichcode auf dem Gebinde.', 'Scanne le code QR sur l’étagère ou le code-barres sur l’emballage.', 'Scansiona il codice QR sullo scaffale o il codice a barre sul collo.', 'Scan the QR code on the shelf or the barcode on the package.'],
  adrFree:        ['ADR-frei', 'Non ADR', 'Non ADR', 'Not ADR'],
  pts:            ['Pkt.', 'pts', 'pt.', 'pts'],
  points:         ['Punkte', 'points', 'punti', 'points'],
  pkg:            ['Gebinde', 'Emballage', 'Collo', 'Package'],
  removed:        ['{x} entfernt', '{x} supprimé', '{x} rimosso', '{x} removed'],
  saved:          ['Gespeichert', 'Enregistré', 'Salvato', 'Saved'],
  added:          ['{n}× {x} hinzugefügt', '{n}× {x} ajouté', '{n}× {x} aggiunto', '{n}× {x} added'],
  newTrQ:         ['Neuer Transport?', 'Nouveau transport ?', 'Nuovo trasporto?', 'New transport?'],
  newTrText:      ['Alle erfassten Gebinde und Transportangaben werden gelöscht.', 'Tous les emballages et données de transport saisis seront effacés.', 'Tutti i colli e i dati di trasporto registrati verranno cancellati.', 'All recorded packages and transport details will be deleted.'],
  deleteAll:      ['Alles löschen', 'Tout effacer', 'Cancella tutto', 'Delete all'],
  cancel:         ['Abbrechen', 'Annuler', 'Annulla', 'Cancel'],
  save:           ['Speichern', 'Enregistrer', 'Salva', 'Save'],

  // Bewertung
  tReady:  ['Bereit', 'Prêt', 'Pronto', 'Ready'],
  tStop:   ['Stopp', 'Stop', 'Stop', 'Stop'],
  tFull:   ['Voll-ADR', 'ADR complet', 'ADR completo', 'Full ADR'],
  tCheck:  ['Prüfen', 'Vérifier', 'Verificare', 'Check'],
  tFree:   ['ADR-frei', 'Non ADR', 'Non ADR', 'Not ADR'],
  tExempt: ['Freigestellt', 'Exempté', 'Esentato', 'Exempt'],
  aEmpty:     ['Noch nichts geladen', 'Rien de chargé', 'Ancora nulla caricato', 'Nothing loaded yet'],
  aEmptyS:    ['Tippe unten auf «Scannen», um das erste Gebinde zu erfassen.', 'Touche « Scanner » en bas pour saisir le premier emballage.', 'Tocca «Scansiona» in basso per registrare il primo collo.', 'Tap “Scan” below to add the first package.'],
  aIncomplete:['Angaben unvollständig', 'Données incomplètes', 'Dati incompleti', 'Details incomplete'],
  aIncompleteS:['Rot markierte Positionen antippen und ergänzen.', 'Touche les positions en rouge et complète-les.', 'Tocca le posizioni in rosso e completale.', 'Tap the items marked in red and complete them.'],
  aBk0:       ['Keine Freistellung – BK 0', 'Pas d’exemption – catégorie 0', 'Nessuna esenzione – categoria 0', 'No exemption – transport category 0'],
  askBoss:    ['Vorgesetzten fragen.', 'Demande à ton supérieur.', 'Chiedi al tuo superiore.', 'Ask your supervisor.'],
  aSpecial:   ['Sonderregel gewählt', 'Règle spéciale choisie', 'Regola speciale scelta', 'Special rule selected'],
  aSpecialOk: ['Freistellung 1.1.3.6 möglich', 'Exemption 1.1.3.6 possible', 'Esenzione 1.1.3.6 possibile', 'Exemption 1.1.3.6 possible'],
  aSpecialOver:['Über 1000 Punkte – Voll-ADR', 'Plus de 1000 points – ADR complet', 'Oltre 1000 punti – ADR completo', 'Over 1000 points – full ADR'],
  aSpecialS:  ['Nur wenn Bedingungen sicher erfüllt.', 'Seulement si les conditions sont remplies avec certitude.', 'Solo se le condizioni sono sicuramente soddisfatte.', 'Only if the conditions are definitely met.'],
  aAllFree:   ['Nur ADR-freie Produkte', 'Uniquement des produits non soumis à l’ADR', 'Solo prodotti non soggetti all’ADR', 'Only products not subject to ADR'],
  aAllFreeS:  ['Kein Beförderungspapier nötig.', 'Pas de document de transport nécessaire.', 'Nessun documento di trasporto necessario.', 'No transport document needed.'],
  aOk:        ['Freistellung nach ADR 1.1.3.6 möglich', 'Exemption selon ADR 1.1.3.6 possible', 'Esenzione secondo ADR 1.1.3.6 possibile', 'Exemption under ADR 1.1.3.6 possible'],
  aOkS:       ['Beförderungspapier mitführen.', 'Emporter le document de transport.', 'Portare con sé il documento di trasporto.', 'Carry the transport document.'],
  aOver:      ['Mehr als 1000 Punkte', 'Plus de 1000 points', 'Più di 1000 punti', 'More than 1000 points'],
  aOverS:     ['Ladung aufteilen oder Vorgesetzten fragen.', 'Répartir le chargement ou demander au supérieur.', 'Dividere il carico o chiedere al superiore.', 'Split the load or ask your supervisor.'],

  // Fehler
  eQty:     ['Anzahl fehlt', 'Nombre manquant', 'Numero mancante', 'Quantity missing'],
  ePerL:    ['Liter je Gebinde fehlt – Etikett prüfen', 'Litres par emballage manquants – vérifier l’étiquette', 'Litri per collo mancanti – controllare l’etichetta', 'Litres per package missing – check the label'],
  ePerKg:   ['Gewicht je Gebinde fehlt – Etikett prüfen', 'Poids par emballage manquant – vérifier l’étiquette', 'Peso per collo mancante – controllare l’etichetta', 'Weight per package missing – check the label'],
  eDens:    ['Dichte fehlt', 'Densité manquante', 'Densità mancante', 'Density missing'],
  eMax:     ['Grenze je Verpackung ({x}) überschritten – Grundklassierung wählen', 'Limite par emballage ({x}) dépassée – choisir la classification de base', 'Limite per imballaggio ({x}) superato – scegliere la classificazione di base', 'Limit per packaging ({x}) exceeded – choose the basic classification'],
  eNotRel:  ['Stoff nicht freigegeben', 'Matière non autorisée', 'Sostanza non autorizzata', 'Substance not approved'],

  // Scanner
  scanTitle:  ['Code scannen', 'Scanner un code', 'Scansiona codice', 'Scan code'],
  scanHint:   ['QR-Etikett oder Strichcode in den Rahmen halten', 'Tenir l’étiquette QR ou le code-barres dans le cadre', 'Tenere l’etichetta QR o il codice a barre nella cornice', 'Hold the QR label or barcode inside the frame'],
  photo:      ['Foto vom Code machen', 'Photographier le code', 'Fotografa il codice', 'Take a photo of the code'],
  camStart:   ['Kamera wird gestartet …', 'Démarrage de la caméra …', 'Avvio della fotocamera …', 'Starting camera …'],
  camNA:      ['<b>Kamera nicht verfügbar.</b><br>Kamerazugriff erlauben oder «Foto vom Code machen» benutzen.', '<b>Caméra indisponible.</b><br>Autoriser l’accès à la caméra ou utiliser « Photographier le code ».', '<b>Fotocamera non disponibile.</b><br>Consenti l’accesso alla fotocamera o usa «Fotografa il codice».', '<b>Camera not available.</b><br>Allow camera access or use “Take a photo of the code”.'],
  scanFail:   ['Scanner konnte nicht starten.', 'Le scanner n’a pas pu démarrer.', 'Impossibile avviare lo scanner.', 'Scanner could not start.'],
  noCode:     ['<b>Kein Code erkannt.</b> Näher ran und scharf fotografieren.', '<b>Aucun code reconnu.</b> Rapproche-toi et prends une photo nette.', '<b>Nessun codice riconosciuto.</b> Avvicinati e scatta una foto nitida.', '<b>No code found.</b> Move closer and take a sharp photo.'],

  // Suche
  searchTitle:['Produkt suchen', 'Chercher un produit', 'Cerca prodotto', 'Find product'],
  searchPh:   ['z.B. Z71, Propan, 1120', 'p.ex. Z71, propane, 1120', 'p.es. Z71, propano, 1120', 'e.g. Z71, propane, 1120'],
  searchHint: ['Name oder UN-Nummer eintippen.', 'Taper le nom ou le numéro ONU.', 'Digitare il nome o il numero ONU.', 'Type the name or UN number.'],
  newCode:    ['Neuer Code', 'Nouveau code', 'Nuovo codice', 'New code'],
  newCodeHint:['Code <b>{x}</b> ist noch unbekannt. Einmal das Produkt wählen – danach wird er automatisch erkannt.', 'Le code <b>{x}</b> est inconnu. Choisis une fois le produit – ensuite il sera reconnu automatiquement.', 'Il codice <b>{x}</b> è sconosciuto. Scegli una volta il prodotto – poi verrà riconosciuto automaticamente.', 'Code <b>{x}</b> is unknown. Pick the product once – after that it is recognised automatically.'],
  free:       ['frei', 'libre', 'libero', 'free'],
  freeSdb:    ['ADR-frei gemäss SDB', 'Non ADR selon la FDS', 'Non ADR secondo la SDS', 'Not ADR according to SDS'],
  notFound:   ['Nichts gefunden', 'Aucun résultat', 'Nessun risultato', 'Nothing found'],
  notFoundS:  ['Anderen Suchbegriff versuchen.', 'Essayer un autre terme.', 'Prova un altro termine.', 'Try another search term.'],

  // Menge
  variants:   ['Klassierung / Sonderregel ›', 'Classification / règle spéciale ›', 'Classificazione / regola speciale ›', 'Classification / special rule ›'],
  standard:   ['Standard', 'Standard', 'Standard', 'Standard'],
  varNote:    ['Im Zweifel immer <b>Grundklassierung</b>. Sonderregel nur nach Rücksprache.', 'En cas de doute, toujours la <b>classification de base</b>. Règle spéciale seulement après accord.', 'In caso di dubbio sempre la <b>classificazione di base</b>. Regola speciale solo dopo consultazione.', 'If in doubt, always use the <b>basic classification</b>. Special rule only after checking.'],
  freeBadge:  ['ADR-frei – kommt nicht aufs Papier', 'Non ADR – ne figure pas sur le document', 'Non ADR – non va sul documento', 'Not ADR – not printed on the document'],
  qtyOf:      ['Anzahl {x}', 'Nombre {x}', 'Numero {x}', 'Number of {x}'],
  litersPer:  ['Liter je {x}', 'Litres par {x}', 'Litri per {x}', 'Litres per {x}'],
  kgPer:      ['Netto-kg je {x}', 'kg net par {x}', 'kg netti per {x}', 'Net kg per {x}'],
  perPh:      ['vom Etikett ablesen', 'lire sur l’étiquette', 'leggere sull’etichetta', 'read from the label'],
  usualPkg:   ['Übliche Gebinde:', 'Emballages usuels :', 'Colli usuali:', 'Usual packages:'],
  addToLoad:  ['Zur Ladung hinzufügen', 'Ajouter au chargement', 'Aggiungi al carico', 'Add to load'],
  liters:     ['Liter', 'litres', 'litri', 'litres'],

  // Menü
  settings:   ['Einstellungen', 'Réglages', 'Impostazioni', 'Settings'],
  appLang:    ['Sprache der App', 'Langue de l’app', 'Lingua dell’app', 'App language'],
  auto:       ['Automatisch (Handysprache)', 'Automatique (langue du téléphone)', 'Automatica (lingua del telefono)', 'Automatic (phone language)'],
  paperLangDef:['Standard-Sprache Beförderungspapier', 'Langue par défaut du document de transport', 'Lingua predefinita del documento di trasporto', 'Default transport document language'],
  printLabels:['QR-Etiketten drucken', 'Imprimer les étiquettes QR', 'Stampa etichette QR', 'Print QR labels'],
  sender:     ['Absender', 'Expéditeur', 'Speditore', 'Consignor'],
  consignee:  ['Empfänger', 'Destinataire', 'Destinatario', 'Consignee'],
  carrier:    ['Beförderer', 'Transporteur', 'Trasportatore', 'Carrier'],
  learned:    ['Gelernte Strichcodes ({x}) übertragen ›', 'Transférer les codes-barres appris ({x}) ›', 'Trasferire i codici a barre appresi ({x}) ›', 'Transfer learned barcodes ({x}) ›'],
  copyNote:   ['Text kopieren und auf einem anderen Handy hier einfügen.', 'Copier le texte et le coller ici sur un autre téléphone.', 'Copia il testo e incollalo qui su un altro telefono.', 'Copy the text and paste it here on another phone.'],
  importBtn:  ['Einfügen übernehmen', 'Importer', 'Importa', 'Import'],
  masterData: ['Stammdaten: Gefahrenstoffliste Stand 03.09.2026 · {x} Produkte', 'Données de base : liste des matières dangereuses du 03.09.2026 · {x} produits', 'Dati di base: elenco sostanze pericolose del 03.09.2026 · {x} prodotti', 'Master data: hazardous substances list of 03.09.2026 · {x} products'],
  codesImported:['Codes übernommen', 'Codes importés', 'Codici importati', 'Codes imported'],
  textInvalid:['Text ungültig', 'Texte invalide', 'Testo non valido', 'Invalid text'],

  // Ansichten
  paperTitle: ['Beförderungspapier', 'Document de transport', 'Documento di trasporto', 'Transport document'],
  printPdf:   ['PDF / Drucken', 'PDF / Imprimer', 'PDF / Stampa', 'PDF / Print'],
  labels:     ['QR-Etiketten', 'Étiquettes QR', 'Etichette QR', 'QR labels'],
  print:      ['Drucken', 'Imprimer', 'Stampa', 'Print'],

  // Beförderungspapier (Druck)
  pTitle:     ['BEFÖRDERUNGSPAPIER GEFÄHRLICHE GÜTER – ADR / SDR', 'DOCUMENT DE TRANSPORT MARCHANDISES DANGEREUSES – ADR / SDR', 'DOCUMENTO DI TRASPORTO MERCI PERICOLOSE – ADR / SDR', 'DANGEROUS GOODS TRANSPORT DOCUMENT – ADR / SDR'],
  pVehicle:   ['Fahrzeug / Kennzeichen', 'Véhicule / immatriculation', 'Veicolo / targa', 'Vehicle / registration'],
  pPos:       ['Pos.', 'Pos.', 'Pos.', 'Item'],
  pDesc:      ['ADR-Beschreibung', 'Désignation ADR', 'Descrizione ADR', 'ADR description'],
  pNum:       ['Anzahl', 'Nombre', 'Numero', 'Number'],
  pKind:      ['Art der Versandstücke', 'Type de colis', 'Tipo di colli', 'Type of packages'],
  pTotal:     ['Gesamtmenge', 'Quantité totale', 'Quantità totale', 'Total quantity'],
  pUnit:      ['Einheit', 'Unité', 'Unità', 'Unit'],
  pBk:        ['BK', 'Cat.', 'Cat.', 'TC'],
  pValue:     ['Berechneter Wert', 'Valeur calculée', 'Valore calcolato', 'Calculated value'],
  pNone:      ['Keine ADR-pflichtigen Positionen', 'Aucune position soumise à l’ADR', 'Nessuna posizione soggetta all’ADR', 'No items subject to ADR'],
  pSummary:   ['Zusammenfassung nach ADR 1.1.3.6', 'Récapitulatif selon ADR 1.1.3.6', 'Riepilogo secondo ADR 1.1.3.6', 'Summary under ADR 1.1.3.6'],
  pHint:      ['Hinweis', 'Remarque', 'Nota', 'Note'],
  bk0:        ['Keine Freistellung', 'Pas d’exemption', 'Nessuna esenzione', 'No exemption'],
  bk1:        ['Stoffspezifischer Faktor', 'Facteur selon la matière', 'Fattore specifico della sostanza', 'Substance-specific factor'],
  bk2:        ['Üblicher Faktor 3', 'Facteur usuel 3', 'Fattore usuale 3', 'Usual factor 3'],
  bk3:        ['Faktor 1', 'Facteur 1', 'Fattore 1', 'Factor 1'],
  bk4:        ['Faktor 0', 'Facteur 0', 'Fattore 0', 'Factor 0'],
  pNetto:     ['Erfasstes Gesamt-Netto [kg]', 'Poids net total saisi [kg]', 'Peso netto totale rilevato [kg]', 'Total net mass recorded [kg]'],
  pPoints:    ['Gesamte ADR-Punkte', 'Total des points ADR', 'Totale punti ADR', 'Total ADR points'],
  pLimit:     ['Grenze 1000 Punkte', 'Limite 1000 points', 'Limite 1000 punti', 'Limit 1000 points'],
  pControl:   ['Kontrollhinweis: Berechnung der Mengenfreistellung nach ADR 1.1.3.6. ADR-freie BK-4-Positionen werden nicht ausgedruckt. Sondervorschrift 375 gilt nur bis 5 L/kg je Einzel- oder Innenverpackung; die 450-Liter-Regel gilt je Einzelverpackung. Verpackung, Kennzeichnung, Zusammenladung, Ladungssicherung, Fahrzeugausrüstung, Fahrerqualifikation und Tunnelroute separat prüfen.',
               'Remarque de contrôle : calcul de l’exemption liée aux quantités selon ADR 1.1.3.6. Les positions de catégorie 4 non soumises à l’ADR ne sont pas imprimées. La disposition spéciale 375 ne s’applique que jusqu’à 5 L/kg par emballage simple ou intérieur ; la règle des 450 litres s’applique par emballage simple. Vérifier séparément l’emballage, le marquage, le chargement en commun, l’arrimage, l’équipement du véhicule, la formation du conducteur et l’itinéraire en tunnel.',
               'Nota di controllo: calcolo dell’esenzione per quantità secondo ADR 1.1.3.6. Le posizioni di categoria 4 non soggette all’ADR non vengono stampate. La disposizione speciale 375 vale solo fino a 5 L/kg per imballaggio semplice o interno; la regola dei 450 litri vale per imballaggio semplice. Verificare separatamente imballaggio, marcatura, carico in comune, fissaggio del carico, equipaggiamento del veicolo, formazione del conducente e percorso in galleria.',
               'Check note: calculation of the quantity exemption under ADR 1.1.3.6. Transport category 4 items not subject to ADR are not printed. Special provision 375 applies only up to 5 L/kg per single or inner packaging; the 450-litre rule applies per single packaging. Check packaging, marking, mixed loading, load securing, vehicle equipment, driver training and tunnel route separately.'],
  pChecked:   ['Kontrolliert durch', 'Contrôlé par', 'Controllato da', 'Checked by'],
  pSign:      ['Datum / Unterschrift', 'Date / signature', 'Data / firma', 'Date / signature'],
};

// Sprache der App: gespeicherte Wahl, sonst Handysprache, sonst Deutsch
function phoneLang() {
  const list = (navigator.languages && navigator.languages.length) ? navigator.languages : [navigator.language || 'de'];
  for (const l of list) { const k = String(l).slice(0, 2).toLowerCase(); if (LANGS.includes(k)) return k; }
  return 'de';
}
let appLangSetting = (() => { try { return JSON.parse(localStorage.getItem('adr_appLang')) || 'auto'; } catch (e) { return 'auto'; } })();
let LANG = appLangSetting === 'auto' ? phoneLang() : appLangSetting;

function t(key, vars, lang) {
  const row = I18N[key];
  if (!row) return key;
  let s = row[LANGS.indexOf(lang || LANG)] ?? row[0];
  if (vars) for (const k in vars) s = s.split('{' + k + '}').join(vars[k]);
  return s;
}

// Statische Texte im HTML übersetzen: data-i18n="schlüssel" / data-i18n-ph="schlüssel" (Platzhalter)
function applyI18n() {
  document.documentElement.lang = LANG;
  document.querySelectorAll('[data-i18n]').forEach(el => { el.innerHTML = t(el.dataset.i18n); });
  document.querySelectorAll('[data-i18n-ph]').forEach(el => { el.placeholder = t(el.dataset.i18nPh); });
}

// Kombinationen für das Beförderungspapier: eine Sprache oder zwei Sprachen
const PAPER_LANG_OPTIONS = (() => {
  const o = LANGS.map(l => [l]);
  for (let i = 0; i < LANGS.length; i++) for (let j = i + 1; j < LANGS.length; j++) o.push([LANGS[i], LANGS[j]]);
  return o.map(a => ({ value: a.join('+'), label: a.map(l => LANG_NAMES[l]).join(' + ') }));
})();
