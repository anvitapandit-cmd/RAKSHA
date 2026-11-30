/* Raksha: browser voice that picks a real Hindi / Marathi voice (no API key needed).
   - Chooses the best installed voice for the language. Marathi falls back to a Hindi voice (same script).
   - Replaces app.js speak(): Sarvam audio when a key is set, otherwise this browser voice.
   Edge has natural Hindi and Marathi voices built in; Chrome has a Hindi voice. */
(() => {
  const CODE = { en: 'en-IN', hi: 'hi-IN', mr: 'mr-IN' };
  const syn = 'speechSynthesis' in window ? window.speechSynthesis : null;
  let voices = [];
  const load = () => { voices = syn ? syn.getVoices() : []; };
  if (syn) { load(); syn.addEventListener('voiceschanged', load); }

  const of = p => voices.filter(v => v.lang.toLowerCase().replace('_', '-').startsWith(p));
  const best = list => list.find(v => /natural|online/i.test(v.name)) || list.find(v => /google/i.test(v.name)) || list[0];
  function pick(lang) {
    if (lang === 'mr') return best(of('mr')) || best(of('hi'));
    if (lang === 'hi') return best(of('hi'));
    return best(of('en-in')) || best(of('en'));
  }
  const trim = t => {
    if (t.length <= 380) return t;
    const cut = t.slice(0, 380), i = Math.max(cut.lastIndexOf('.'), cut.lastIndexOf('।'), cut.lastIndexOf('?'));
    return i > 80 ? cut.slice(0, i + 1) : cut;
  };

  // returns true if a matching voice was found
  window.rakshaBrowserSay = (text, lang, done) => {
    if (!syn) { if (done) done(); return false; }
    load(); syn.cancel();
    const u = new SpeechSynthesisUtterance(trim(text));
    const v = pick(lang);
    if (v) { u.voice = v; u.lang = v.lang; } else u.lang = CODE[lang] || 'en-IN';
    u.rate = 0.95;
    u.onend = u.onerror = () => { if (done) done(); };
    syn.speak(u);
    return !!v;
  };
  window.rakshaVoices = () => voices.map(v => v.name + ' (' + v.lang + ')');

  let audio = null;
  window.speak = async (text, lang, btn) => {
    if (audio) { audio.pause(); audio = null; }
    if (syn) syn.cancel();
    if (btn) btn.disabled = true;
    try {
      if (state.sarvam) {
        const j = await jsend('/api/tts', { text, lang });
        if (j.audio) { audio = new Audio('data:audio/wav;base64,' + j.audio); await audio.play(); return; }
      }
    } catch (e) { /* fall back to the browser voice */ }
    finally { if (btn) btn.disabled = false; }
    window.rakshaBrowserSay(text, lang);
  };
})();