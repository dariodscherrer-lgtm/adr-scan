// Besucher-Herkunft ohne Cookies: woher kommt jemand (Google, Link, QR …) und ungefähr aus welcher Region (Zeitzone).
// Keine IP, keine Namen. Gerät = dieselbe zufällige ID wie in der App. Einmal pro Sitzung.
(function () {
  var URL_ = 'https://lhrlfgbkirhqwscltgup.supabase.co', KEY = 'sb_publishable_yGO9vj_9nP9-HiTA5GmztA_q5NoIYw3';
  var href = location.href, ref = document.referrer;      // sofort merken, bevor die App die Adresse aufräumt
  try { if (sessionStorage.getItem('adr_visit')) return; sessionStorage.setItem('adr_visit', '1'); } catch (e) {}

  function host(u) { try { return new URL(u).hostname.replace(/^www\./, ''); } catch (e) { return ''; } }
  function source() {
    var q; try { q = new URL(href).searchParams; } catch (e) { q = new URLSearchParams(''); }
    if ((window.matchMedia && matchMedia('(display-mode: standalone)').matches) || navigator.standalone)
      return q.get('zugang') ? 'App (Startbildschirm, ' + q.get('zugang').slice(0, 20) + ')' : 'App (Startbildschirm)';
    var tag = q.get('utm_source') || q.get('src') || q.get('quelle');
    if (tag) return tag.slice(0, 40);
    if (q.get('zugang')) return 'Firmen-Link (' + q.get('zugang').slice(0, 20) + ')';
    if (q.get('invite')) return 'Einladung';
    var r = host(ref), me = location.hostname.replace(/^www\./, '');
    if (r && r !== me) {
      if (/(^|\.)google\./.test(r)) return 'Google';
      if (/bing\.com$/.test(r)) return 'Bing';
      if (/duckduckgo/.test(r)) return 'DuckDuckGo';
      if (/ecosia/.test(r)) return 'Ecosia';
      if (/yahoo|search\.ch|startpage|brave|qwant/.test(r)) return 'Andere Suchmaschine';
      if (/linkedin|lnkd\.in/.test(r)) return 'LinkedIn';
      if (/facebook|fb\.com|fb\.me/.test(r)) return 'Facebook';
      if (/instagram/.test(r)) return 'Instagram';
      if (/tiktok/.test(r)) return 'TikTok';
      if (/(^|\.)t\.co$|twitter|x\.com/.test(r)) return 'X / Twitter';
      if (/whatsapp/.test(r)) return 'WhatsApp';
      if (/youtube|youtu\.be/.test(r)) return 'YouTube';
      if (/chatgpt|openai|claude\.ai|perplexity|gemini/.test(r)) return 'KI-Chat (' + r + ')';
      return r.slice(0, 40);
    }
    if (r === me) {
      if (/\/produkte/.test(ref)) return 'Produktseiten';
      if (/1000-punkte/.test(ref)) return 'Seite 1000-Punkte-Regel';
      return 'Eigene Seite';
    }
    if ((window.matchMedia && matchMedia('(display-mode: standalone)').matches) || navigator.standalone) return 'App (Startbildschirm)';
    return 'Direkt (Link, Mail, WhatsApp, QR)';
  }
  function region() {
    var tz = ''; try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch (e) {}
    var m = { 'Europe/Zurich': 'Schweiz', 'Europe/Vaduz': 'Liechtenstein', 'Europe/Vienna': 'Österreich', 'Europe/Berlin': 'Deutschland',
      'Europe/Busingen': 'Deutschland', 'Europe/Paris': 'Frankreich', 'Europe/Rome': 'Italien', 'Europe/Amsterdam': 'Niederlande',
      'Europe/Brussels': 'Belgien', 'Europe/London': 'Grossbritannien', 'Europe/Madrid': 'Spanien', 'Europe/Lisbon': 'Portugal',
      'Europe/Warsaw': 'Polen', 'Europe/Prague': 'Tschechien', 'Europe/Luxembourg': 'Luxemburg' };
    return m[tz] || tz || '–';
  }
  function device() {
    try {
      var d = JSON.parse(localStorage.getItem('adr_dev') || 'null');
      if (!d) { d = 'd' + Math.random().toString(36).slice(2) + Date.now().toString(36); localStorage.setItem('adr_dev', JSON.stringify(d)); }
      return d;
    } catch (e) { return 'd' + Math.random().toString(36).slice(2) + Date.now().toString(36); }
  }
  var body = JSON.stringify({ p_device: device(), p_source: source(), p_region: region(),
    p_lang: (navigator.language || '').slice(0, 12), p_page: location.pathname.slice(0, 120) });
  setTimeout(function () {
    if (navigator.onLine === false) return;
    fetch(URL_ + '/rest/v1/rpc/track_visit', { method: 'POST', keepalive: true,
      headers: { 'Content-Type': 'application/json', apikey: KEY }, body: body }).catch(function () {});
  }, 1500);
})();
