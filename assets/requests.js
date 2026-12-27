/* Villa Brando — pagina "Richieste speciali" / "Special requests"
   Schede, campi condizionali e invio del modulo.
   L'invio passa da Web3Forms (servizio gratuito per siti statici): una chiave per ogni
   indirizzo che deve ricevere la richiesta. Le chiavi Web3Forms non sono segrete.
   Se le chiavi mancano o l'invio non riesce, il visitatore può mandare lo stesso
   riepilogo su WhatsApp o per email. */
(function () {
  'use strict';

  var WEB3FORMS_KEYS = [
    // villabrando.italy@gmail.com
    '1afd3586-c98e-42d9-8e09-b3b0781b24fb',
    // giorgiomicol@gmail.com
    'ac551338-68e8-4abb-9baf-09d2bb10dd14'
  ].filter(Boolean);
  var WHATSAPP = '393519768732';
  var EMAIL = 'villabrando.italy@gmail.com';

  var root = document.querySelector('[data-rq]');
  if (!root) return;
  var S = {};
  try { S = JSON.parse(root.getAttribute('data-rq-strings') || '{}'); } catch (e) {}

  /* Schede */
  var tabs = Array.prototype.slice.call(root.querySelectorAll('[role="tab"]'));
  function select(tab) {
    tabs.forEach(function (t) {
      var on = t === tab;
      t.setAttribute('aria-selected', on ? 'true' : 'false');
      t.tabIndex = on ? 0 : -1;
      document.getElementById(t.getAttribute('aria-controls')).hidden = !on;
    });
  }
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { select(t); });
    t.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
        var n = tabs[(i + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length];
        select(n); n.focus(); e.preventDefault();
      }
    });
  });
  function fromHash() {
    if (!tabs.length) return; // pagine con un solo modulo (es. Business Stay)
    var hash = (location.hash || '').replace('#', '');
    select(/^(stay|soggiorno|soggiorni|eventi?|events?)$/.test(hash) ? tabs[1] : tabs[0]);
  }
  window.addEventListener('hashchange', fromHash);
  fromHash();

  /* Campi che compaiono solo con una certa risposta (data-show-if="nome=valore") */
  function refresh(form) {
    form.querySelectorAll('[data-show-if]').forEach(function (box) {
      var p = box.getAttribute('data-show-if').split('=');
      var checked = form.querySelector('input[name="' + p[0] + '"]:checked');
      box.hidden = !(checked && checked.value === p.slice(1).join('='));
    });
  }

  /* Riepilogo leggibile, con le etichette della pagina */
  function summary(form) {
    var lines = [form.getAttribute('data-subject'), ''];
    var seen = {};
    form.querySelectorAll('.cv-rq-field, fieldset.cv-rq-set, .cv-rq-check').forEach(function (el) {
      if (el.closest('[hidden]')) return;
      if (el.matches('fieldset')) {
        var r = el.querySelector(':scope > .cv-rq-choice input:checked');
        if (r) lines.push(el.querySelector('legend').textContent.trim() + ': ' + r.value);
        return;
      }
      if (el.matches('.cv-rq-check')) {
        var c = el.querySelector('input');
        if (c.checked) lines.push(el.textContent.trim());
        return;
      }
      var f = el.querySelector('input, textarea, select');
      if (!f || seen[f.id] || !f.value.trim()) return;
      seen[f.id] = 1;
      var label = el.querySelector('label').cloneNode(true);
      var small = label.querySelector('small'); if (small) small.remove();
      var v = f.value.trim();
      if (f.type === 'date' && /^\d{4}-\d{2}-\d{2}$/.test(v)) v = v.split('-').reverse().join('/');
      lines.push(label.textContent.trim() + ': ' + v);
    });
    return lines.join('\n');
  }

  function showResult(form, ok, text) {
    var box = form.querySelector('.cv-rq-result');
    box.querySelector('h3').textContent = ok ? (S.ok_title || '') : '';
    box.querySelector('h3').hidden = !ok;
    box.querySelector('p').textContent = ok ? (S.ok_text || '') : (S.err_text || '');
    box.querySelector('[data-rq-wa]').textContent = ok ? (S.wa || '') : (S.wa_only || S.wa || '');
    box.querySelector('[data-rq-wa]').href = 'https://wa.me/' + WHATSAPP + '?text=' + encodeURIComponent(text);
    box.querySelector('[data-rq-mail]').href = 'mailto:' + EMAIL + '?subject=' +
      encodeURIComponent(form.getAttribute('data-subject')) + '&body=' + encodeURIComponent(text);
    box.hidden = false;
    box.scrollIntoView({ behavior: 'smooth', block: 'center' });
  }

  function send(form, text) {
    if (!WEB3FORMS_KEYS.length || !window.fetch) return Promise.reject(new Error('no-keys'));
    var data = {};
    new FormData(form).forEach(function (v, k) { if (k !== 'privacy' && k !== 'botcheck') data[k] = v; });
    var name = data.agency ? data.agency + ' — ' + (data.name || '') : (data.name || '');
    return Promise.all(WEB3FORMS_KEYS.map(function (key) {
      return fetch('https://api.web3forms.com/submit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
        body: JSON.stringify({
          access_key: key,
          subject: 'Villa Brando — ' + form.getAttribute('data-subject') + (name ? ' — ' + name : ''),
          from_name: 'Sito Villa Brando',
          replyto: data.email || '',
          botcheck: form.querySelector('[name="botcheck"]').checked,
          message: text
        })
      }).then(function (r) { return r.json(); }).then(function (j) {
        if (!j.success) throw new Error(j.message || 'error');
      });
    })).then(function () { return true; }, function (e) {
      // basta che almeno un indirizzo l'abbia ricevuta? No: in caso di errore offriamo comunque WhatsApp/email
      throw e;
    });
  }

  root.querySelectorAll('[data-rq-form]').forEach(function (form) {
    form.addEventListener('change', function () { refresh(form); });
    refresh(form);
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (form.querySelector('[name="botcheck"]').checked) return;
      var btn = form.querySelector('button[type="submit"]');
      var text = summary(form);
      btn.disabled = true; btn.textContent = S.sending || '…';
      send(form, text).then(function () {
        showResult(form, true, text);
        // richiesta inviata: evento per Google Analytics (solo se il visitatore ha accettato i cookie, gestito da site.js)
        try { if (window.vbGtag) window.vbGtag('event', 'generate_lead', { form_name: form.getAttribute('data-rq-form') || 'richiesta', page_path: location.pathname }); } catch (err) {}
        btn.hidden = true;
      }, function () {
        showResult(form, false, text);
        btn.disabled = false; btn.textContent = S.send || 'OK';
      });
    });
  });
})();
