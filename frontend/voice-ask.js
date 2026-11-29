/* Raksha Round 2: key-free voice questions for the Assistant and Public View tabs.
   Loaded after app.js and public.js. When the browser has speech recognition and no Sarvam key is set,
   the existing "Voice" buttons use the browser instead (they used to say "needs a key").
   The spoken question is typed into the box, sent with the normal Ask button, and the answer is read aloud.
   With a Sarvam key set, the original Sarvam handlers run untouched. */
(() => {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  const CODES = { en: 'en-IN', hi: 'hi-IN', mr: 'mr-IN' };
  const SILENCE_MS = 2200, NO_SPEECH_MS = 8000;
  const ERR = {
    'not-allowed': 'Microphone blocked. Allow mic access, or type.',
    'service-not-allowed': 'Microphone blocked. Allow mic access, or type.',
    'audio-capture': 'No microphone found. Type your question.',
    'network': 'Speech recognition needs internet. Type your question.',
    'no-speech': 'Did not catch that. Press Voice and try again.'
  };
  const CFG = {
    'btn-ask-mic': { input: '#ask-text', send: '#btn-ask', chat: '#chat', lang: () => $('#va-lang').value },
    'btn-pask-mic': { input: '#pask-text', send: '#btn-pask', chat: '#pchat', lang: () => ($('#p-lang').value === 'auto' ? 'en' : $('#p-lang').value) }
  };

  // Assistant tab has no language picker, so add one beside its Voice button.
  const askMic = $('#btn-ask-mic');
  if (askMic) askMic.insertAdjacentHTML('beforebegin',
    '<select id="va-lang" aria-label="Speak in"><option value="en">English</option><option value="hi">हिन्दी</option><option value="mr">मराठी</option></select>');

  let cur = null, pending = null;

  function note(c, msg) {
    const input = $(c.input), old = c.ph;
    input.placeholder = msg;
    setTimeout(() => { input.placeholder = old; }, 3500);
  }
  function arm() {
    clearTimeout(cur.timer);
    cur.timer = setTimeout(finish, (cur.text + cur.interim).trim() ? SILENCE_MS : NO_SPEECH_MS);
  }
  function end() {
    if (!cur) return null;
    const c = cur; cur = null;
    clearTimeout(c.timer);
    c.btn.textContent = c.label; c.btn.classList.remove('recording');
    $(c.cfg.input).placeholder = c.ph;
    c.r.onend = null; c.r.onerror = null;
    try { c.r.stop(); } catch (e) { /* already stopped */ }
    return c;
  }
  function finish() {
    const c = end(); if (!c) return;
    const t = (c.text + ' ' + c.interim).trim();
    if (!t) return note({ input: c.cfg.input, ph: c.ph }, ERR['no-speech']);
    $(c.cfg.input).value = t;
    pending = { chat: c.cfg.chat, lang: c.lang, at: Date.now() };
    $(c.cfg.send).click();
  }
  function begin(btn, cfg) {
    const lang = cfg.lang();
    const r = new SR();
    r.lang = CODES[lang] || 'en-IN'; r.continuous = true; r.interimResults = true;
    const input = $(cfg.input);
    cur = { btn, cfg, r, lang, text: '', interim: '', timer: null, label: btn.textContent, ph: input.placeholder };
    r.onresult = e => {
      let fin = '', tmp = '';
      for (let i = 0; i < e.results.length; i++) {
        if (e.results[i].isFinal) fin += e.results[i][0].transcript + ' '; else tmp += e.results[i][0].transcript;
      }
      cur.text = fin; cur.interim = tmp;
      input.value = (fin + ' ' + tmp).trim();
      arm();
    };
    r.onerror = e => {
      if (e.error === 'aborted') return;
      const c = end(); if (c) note({ input: cfg.input, ph: c.ph }, ERR[e.error] || 'Voice input failed. Type your question.');
    };
    r.onend = () => { if (cur && cur.r === r) finish(); };
    try { r.start(); } catch (e) { cur = null; return note({ input: cfg.input, ph: input.placeholder }, 'Could not start the microphone.'); }
    btn.textContent = 'Stop'; btn.classList.add('recording');
    input.placeholder = 'Listening…';
    arm();
  }

  // Capture phase: runs before the old handlers, which are skipped when we take over.
  document.addEventListener('click', e => {
    const btn = e.target.closest('#btn-ask-mic, #btn-pask-mic');
    if (!btn || !SR || state.sarvam) return;
    e.stopImmediatePropagation(); e.preventDefault();
    if (cur && cur.btn === btn) return finish();
    if (cur) end();
    begin(btn, CFG[btn.id]);
  }, true);

  // Read the answer aloud when the question was spoken.
  function trim(t) {
    if (t.length <= 420) return t;
    const cut = t.slice(0, 420), i = Math.max(cut.lastIndexOf('.'), cut.lastIndexOf('।'));
    return i > 80 ? cut.slice(0, i + 1) : cut;
  }
  [['#chat', '#chat'], ['#pchat', '#pchat']].forEach(([sel]) => {
    const box = $(sel); if (!box) return;
    new MutationObserver(list => {
      if (!pending || pending.chat !== sel || Date.now() - pending.at > 30000) return;
      for (const m of list) for (const n of m.addedNodes) {
        if (n.nodeType !== 1 || !n.classList.contains('msg') || n.classList.contains('me')) continue;
        const body = n.querySelector('.body'); if (!body) continue;
        const text = trim(body.firstChild ? body.firstChild.textContent : body.textContent);
        const lang = pending.lang; pending = null;
        speak(text, lang);
        return;
      }
    }).observe(box, { childList: true });
  });
})();