/* Raksha Round 2: guided voice report (one conversation, three steps).
   Loaded after app.js. Reuses its globals: $, $$, esc, api, jsend, state, Recorder.
   1 Describe: tap the mic and speak.  2 Answer: Raksha asks what is missing, out loud, and listens.
   3 Report: a clean summary of the report is shown and read back.
   Input: browser SpeechRecognition (no key) or Sarvam STT. Output: Sarvam TTS if a key is set, else browser voice. */
(() => {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  const CODES = { en: 'en-IN', hi: 'hi-IN', mr: 'mr-IN' };
  const SILENCE_MS = 2200, NO_SPEECH_MS = 9000, MAX_ROUNDS = 3, MAX_RECORD_MS = 25000;
  const GREETING = 'Hello. Tap the microphone and tell me what is happening. You can also share your location.';
  const IDLE_MSG = 'Tap the microphone and describe what is happening.';

  const v = {
    mode: 'idle', lang: 'en', rec: null, recorder: null, timer: null, text: '', interim: '',
    reportId: null, rounds: 0, qa: [], pendingQ: '', last: null, audio: null, endSay: null, wave: null, map: null, pin: null
  };
  const el = {
    card: $('#rp-card'), convo: $('#rp-convo'), mic: $('#vf-mic'), state: $('#vf-state'), live: $('#vf-live'),
    lang: $('#vf-lang'), wave: $('#vf-wave'), text: $('#rp-text'), send: $('#rp-send'), gps: $('#rp-gps'),
    mapWrap: $('#rp-map-wrap'), mapBox: $('#rp-map'), mapCap: $('#rp-map-cap'), final: $('#rp-final'), steps: $$('.rp-step')
  };
  if (!el.mic) return;

  /* ---------- small helpers ---------- */
  function setMode(mode, msg) {
    v.mode = mode;
    el.card.dataset.mode = mode;
    if (msg !== undefined) el.state.textContent = msg;
    el.mic.setAttribute('aria-pressed', mode === 'listening');
  }
  function setStep(n) {
    el.steps.forEach((s, i) => { s.classList.toggle('on', i === n - 1); s.classList.toggle('done', i < n - 1); });
  }
  function addMsg(who, text) {
    el.convo.insertAdjacentHTML('beforeend', `<div class="rp-msg ${who}"><div class="rp-who">${who === 'me' ? 'You' : 'Raksha'}</div><div class="rp-body">${esc(text)}</div></div>`);
    el.convo.scrollTop = el.convo.scrollHeight;
  }

  /* ---------- waveform ---------- */
  async function startWave() {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const Ctx = window.AudioContext || window.webkitAudioContext;
      const ctx = new Ctx(), an = ctx.createAnalyser();
      an.fftSize = 128;
      ctx.createMediaStreamSource(stream).connect(an);
      const buf = new Uint8Array(an.frequencyBinCount), g = el.wave.getContext('2d');
      const w = { stream, ctx, raf: 0 };
      const draw = () => {
        an.getByteFrequencyData(buf);
        g.clearRect(0, 0, el.wave.width, el.wave.height);
        g.fillStyle = '#0a0a0a';
        const bars = 36, bw = el.wave.width / bars;
        for (let i = 0; i < bars; i++) {
          const h = Math.max(3, (buf[i] / 255) * el.wave.height);
          g.fillRect(i * bw + 2, (el.wave.height - h) / 2, bw - 4, h);
        }
        w.raf = requestAnimationFrame(draw);
      };
      draw();
      v.wave = w;
    } catch (e) { /* visual only */ }
  }
  function stopWave() {
    const w = v.wave; if (!w) return;
    cancelAnimationFrame(w.raf);
    w.stream.getTracks().forEach(t => t.stop());
    w.ctx.close().catch(() => {});
    el.wave.getContext('2d').clearRect(0, 0, el.wave.width, el.wave.height);
    v.wave = null;
  }

  /* ---------- speaking ---------- */
  function stopSpeech() {
    if (v.audio) { v.audio.pause(); v.audio = null; }
    if ('speechSynthesis' in window) speechSynthesis.cancel();
    if (v.endSay) { const f = v.endSay; v.endSay = null; f(); }
  }
  function say(text, lang) {
    return new Promise(async resolve => {
      stopSpeech();
      setMode('speaking', 'Raksha is speaking…');
      let done = false;
      const end = () => { if (!done) { done = true; v.endSay = null; resolve(); } };
      v.endSay = end;
      if (state.sarvam) {
        try {
          const j = await jsend('/api/tts', { text, lang });
          if (j.audio) {
            const a = new Audio('data:audio/wav;base64,' + j.audio);
            v.audio = a; a.onended = end; a.onerror = end;
            await a.play();
            return;
          }
        } catch (e) { /* fall back to browser voice */ }
      }
      if ('speechSynthesis' in window) {
        const u = new SpeechSynthesisUtterance(text);
        u.lang = CODES[lang] || 'en-IN';
        u.onend = end; u.onerror = end;
        speechSynthesis.speak(u);
      } else end();
    });
  }

  /* ---------- listening ---------- */
  const ERRORS = {
    'not-allowed': 'Microphone blocked. Allow mic access in the address bar, or type below.',
    'service-not-allowed': 'Microphone blocked. Allow mic access, or type below.',
    'audio-capture': 'No microphone found. Plug one in, or type below.',
    'network': 'Speech recognition needs internet in this browser. Type below instead.',
    'no-speech': 'I did not catch that. Tap the microphone and try again.'
  };
  function fail(msg) { clearTimeout(v.timer); stopWave(); setMode('error', msg); }
  function armTimer() {
    clearTimeout(v.timer);
    const has = (v.text + v.interim).trim().length > 0;
    v.timer = setTimeout(finish, has ? SILENCE_MS : NO_SPEECH_MS);
  }
  function abortListening() {
    clearTimeout(v.timer); stopWave();
    if (v.rec) { const r = v.rec; v.rec = null; r.onend = null; r.onerror = null; try { r.abort(); } catch (e) { /* ignore */ } }
    if (v.recorder) { v.recorder.stop().catch(() => {}); v.recorder = null; }
    v.text = ''; v.interim = ''; el.live.textContent = '';
  }

  function startBrowser() {
    const r = new SR();
    r.lang = CODES[v.lang]; r.continuous = true; r.interimResults = true;
    v.text = ''; v.interim = '';
    r.onresult = e => {
      let fin = '', tmp = '';
      for (let i = 0; i < e.results.length; i++) {
        if (e.results[i].isFinal) fin += e.results[i][0].transcript + ' '; else tmp += e.results[i][0].transcript;
      }
      v.text = fin; v.interim = tmp;
      el.live.textContent = (fin + ' ' + tmp).trim();
      armTimer();
    };
    r.onerror = e => { if (e.error !== 'aborted') { v.rec = null; fail(ERRORS[e.error] || 'Voice input failed (' + e.error + '). Try again or type.'); } };
    r.onend = () => { if (v.mode === 'listening') finish(); };
    v.rec = r;
    try { r.start(); } catch (e) { return fail('Could not start the microphone. Try again.'); }
    setMode('listening', v.pendingQ ? 'Listening for your answer…' : 'Listening… speak now.');
    startWave(); armTimer();
  }
  async function startRecorder() {
    v.recorder = new Recorder();
    try { await v.recorder.start(); } catch (e) { v.recorder = null; return fail(ERRORS['not-allowed']); }
    setMode('listening', 'Recording… tap the microphone again when you are done.');
    startWave();
    clearTimeout(v.timer);
    v.timer = setTimeout(finish, MAX_RECORD_MS);
  }
  function start() {
    stopSpeech();
    if (SR) return startBrowser();
    if (state.sarvam) return startRecorder();
    fail('This browser has no speech recognition. Use Chrome or Edge, or type below.');
  }
  async function finish() {
    if (v.mode !== 'listening') return;
    clearTimeout(v.timer); stopWave();
    let text = (v.text + ' ' + v.interim).trim();
    if (v.rec) { const r = v.rec; v.rec = null; r.onend = null; try { r.stop(); } catch (e) { /* ignore */ } }
    if (v.recorder) {
      setMode('processing', 'Transcribing…');
      try {
        const out = await v.recorder.stop(); v.recorder = null;
        const fd = new FormData(); fd.append('audio', out.blob, 'v.wav'); fd.append('lang', v.lang);
        text = ((await api('/api/transcribe', { method: 'POST', body: fd })).transcript || '').trim();
      } catch (e) { v.recorder = null; return fail('Could not transcribe: ' + e.message); }
    }
    if (!text) return fail(ERRORS['no-speech']);
    submit(text);
  }

  /* ---------- location map ---------- */
  function showPin(lat, lng, caption, tip) {
    el.mapWrap.hidden = false;
    el.mapCap.textContent = caption;
    if (typeof L === 'undefined') { el.mapBox.hidden = true; return; }   // offline: caption only
    el.mapBox.hidden = false;
    if (!v.map) {
      v.map = L.map('rp-map', { zoomControl: true, scrollWheelZoom: false });
      L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { attribution: '&copy; OpenStreetMap contributors', maxZoom: 19 }).addTo(v.map);
    }
    setTimeout(() => {
      v.map.invalidateSize();
      v.map.setView([lat, lng], 15);
      if (v.pin) v.pin.remove();
      v.pin = L.layerGroup([
        L.circle([lat, lng], { radius: 150, color: '#0a0a0a', weight: 1, dashArray: '5 6', fillOpacity: 0.05, interactive: false }),
        L.circleMarker([lat, lng], { radius: 10, color: '#0a0a0a', weight: 3, fillColor: '#0a0a0a', fillOpacity: 0.9 }).bindTooltip(tip, { permanent: true, direction: 'top' })
      ]).addTo(v.map);
    }, 60);
  }
  function showLocation(r) {
    if (r.lat == null || (r.loc_conf || 0) < 0.5) return;
    if (r.location_name === 'Shared GPS location') showPin(r.lat, r.lng, 'You are here. This is the location shared from your device.', 'You are here');
    else showPin(r.lat, r.lng, `Raksha understood the area as ${r.location_name}. The pin is approximate.`, r.location_name);
  }
  el.gps.addEventListener('click', () => {
    if (!navigator.geolocation) { el.state.textContent = 'Location is not available in this browser. Say the area name instead.'; return; }
    el.gps.disabled = true;
    el.state.textContent = 'Getting your location…';
    navigator.geolocation.getCurrentPosition(p => {
      el.gps.disabled = false;
      const g = { lat: p.coords.latitude, lng: p.coords.longitude };
      state.gps = g;
      showPin(g.lat, g.lng, 'You are here. This is the location shared from your device.', 'You are here');
      if (v.reportId && v.pendingQ) {                       // answering "which area?" with the device location
        abortListening(); stopSpeech();
        submit('My location is shared.', { gps: g, label: 'Shared my location.' });
      } else {
        el.state.textContent = v.reportId ? 'Location noted.' : 'Location attached. Now tap the microphone and tell me what is happening.';
      }
    }, () => {
      el.gps.disabled = false;
      el.state.textContent = 'Could not read your location. Say the area name instead.';
    }, { enableHighAccuracy: true, timeout: 10000 });
  });

  /* ---------- the conversation ---------- */
  async function submit(text, opts = {}) {
    setMode('processing', 'Understanding your report…');
    el.live.textContent = '';
    addMsg('me', opts.label || text);
    try {
      let r;
      const asked = v.pendingQ;
      if (v.reportId) {
        const body = { text, lang: v.lang };
        if (opts.gps) { body.lat = opts.gps.lat; body.lng = opts.gps.lng; }
        r = await jsend(`/api/reports/${v.reportId}/followup`, body);
        v.qa.push({ q: asked || 'More detail', a: opts.label || text });
      } else {
        const fd = new FormData(); fd.append('text', text); fd.append('lang', v.lang);
        if (state.gps) { fd.append('lat', state.gps.lat); fd.append('lng', state.gps.lng); }
        r = await api('/api/reports', { method: 'POST', body: fd });
        v.reportId = r.id; v.rounds = 0;
        v.qa = [{ q: 'What is happening?', a: text }];
      }
      v.last = r; state.current = r;
      showLocation(r);

      const where = r.location_name && r.loc_conf >= 0.5 ? ` near ${r.location_name === 'Shared GPS location' ? 'your location' : r.location_name}` : '';
      addMsg('bot', `I understood: ${r.incident_label}${where}${r.people ? ', ' + r.people + ' people' : ''}.`);
      const lang = r.reply_lang || v.lang;

      if (r.followup_question && v.rounds < MAX_ROUNDS) {
        v.rounds++; v.pendingQ = r.followup_question;
        addMsg('bot', r.followup_question);
        setStep(2);
        if ((r.missing || []).includes('location')) el.state.textContent = 'Say the area name, or tap "Share my location".';
        await say(r.followup_question, lang);
        return start();
      }
      v.pendingQ = '';
      setStep(3);
      showFinal(r);
      await say(r.reply_text, lang);
      setMode('idle', 'Report sent. A person in the control room will review it.');
    } catch (e) { fail(e.message); }
  }

  function showFinal(r) {
    const loc = r.location_name ? (r.location_name === 'Shared GPS location' ? 'Your shared location' : r.location_name) : 'Not shared';
    el.final.hidden = false;
    el.final.innerHTML = `
      <div class="res-head"><span class="tag">Sent to the control room</span><h2>${esc(r.incident_label)}</h2></div>
      <p class="mute small" style="margin-top:8px">Report #${r.id} · unverified citizen report</p>
      <div class="kv">
        <div><div class="k">Where</div><div class="v">${esc(loc)}</div></div>
        <div><div class="k">People affected</div><div class="v">${r.people ?? 'Not stated'}</div></div>
      </div>
      ${r.resource_names && r.resource_names.length ? `<h4>Help likely needed</h4><div>${r.resource_names.map(x => `<span class="pill">${esc(x)}</span>`).join('')}</div>` : ''}
      <h4>What you told us</h4>
      <ul class="why">${v.qa.map(x => `<li><strong>${esc(x.q)}</strong><br>${esc(x.a)}</li>`).join('')}</ul>
      <h4>Raksha's reply</h4>
      <blockquote lang="${esc(r.reply_lang)}">${esc(r.reply_text)}</blockquote>
      <div class="notice">A person in the control room will check this report. In immediate danger, call <strong>112</strong>.</div>
      <div class="actions"><button class="btn ghost" id="rp-listen" type="button">Listen again</button><button class="btn" id="rp-new" type="button">Report something else</button></div>`;
    $('#rp-listen').onclick = () => say(r.reply_text, r.reply_lang || v.lang).then(() => setMode('idle', 'Report sent.'));
    $('#rp-new').onclick = () => reset();
    el.final.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  function reset() {
    abortListening(); stopSpeech();
    Object.assign(v, { reportId: null, rounds: 0, qa: [], pendingQ: '', last: null });
    state.gps = null;
    el.convo.innerHTML = '';
    el.final.hidden = true; el.final.innerHTML = '';
    el.mapWrap.hidden = true;
    addMsg('bot', GREETING);
    setStep(1);
    setMode('idle', IDLE_MSG);
  }

  /* ---------- events ---------- */
  el.mic.addEventListener('click', () => {
    if (v.mode === 'listening') return finish();
    if (v.mode === 'processing') return;
    if (v.mode === 'speaking') {
      stopSpeech();
      return v.pendingQ ? start() : setMode('idle', IDLE_MSG);
    }
    if (v.reportId && !v.pendingQ) reset();      // previous report is finished: start a new one
    start();
  });
  function sendTyped() {
    const t = el.text.value.trim();
    if (!t || v.mode === 'processing') return;
    el.text.value = '';
    abortListening(); stopSpeech();
    if (v.reportId && !v.pendingQ) reset();
    submit(t);
  }
  el.send.addEventListener('click', sendTyped);
  el.text.addEventListener('keydown', e => { if (e.key === 'Enter') sendTyped(); });
  el.lang.addEventListener('change', () => {
    v.lang = el.lang.value;
    const sel = $('#lang'); if (sel) sel.value = v.lang;
  });
  window.addEventListener('beforeunload', stopSpeech);

  /* ---------- try-an-example buttons (work without a microphone) ---------- */
  const exBox = $('#rp-examples');
  if (exBox && typeof SAMPLES !== 'undefined') {
    exBox.innerHTML = SAMPLES.map((s, i) => `<button class="chip" data-i="${i}" type="button">${esc(s.label)}</button>`).join('');
    exBox.addEventListener('click', e => {
      const b = e.target.closest('.chip'); if (!b || v.mode === 'processing') return;
      const s = SAMPLES[+b.dataset.i];
      abortListening(); stopSpeech();
      if (v.reportId) reset();
      v.lang = s.lang; el.lang.value = s.lang;
      const sel = $('#lang'); if (sel) sel.value = s.lang;
      submit(s.text);
    });
  }

  reset();
})();