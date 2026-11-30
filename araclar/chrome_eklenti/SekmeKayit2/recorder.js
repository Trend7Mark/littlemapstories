// Records the captured tab with the browser's own MediaRecorder. A level meter watches the sound:
// once the reading has started, SILENCE_END seconds of silence end the recording and download it.
const SILENCE_END = 6;          // seconds of silence after the reading = finished
const LEVEL = 0.003;            // RMS below this counts as silence
let rec = null, chunks = [], stream = null, ctx = null, timer = null;
let heard = 0, quietSince = null;
async function start(streamId) {
  stream = await navigator.mediaDevices.getUserMedia({
    audio: { mandatory: { chromeMediaSource: "tab", chromeMediaSourceId: streamId } }, video: false
  });
  // The captured tab is not routed to the speakers, so the recording is silent on your side.
  const type = MediaRecorder.isTypeSupported("audio/webm;codecs=opus") ? "audio/webm;codecs=opus" : "audio/webm";
  rec = new MediaRecorder(stream, { mimeType: type, audioBitsPerSecond: 256000 });
  chunks = [];
  rec.ondataavailable = e => { if (e.data && e.data.size) chunks.push(e.data); };
  rec.start(1000);
  // level meter (not connected to the speakers)
  ctx = new AudioContext();
  const an = ctx.createAnalyser(); an.fftSize = 2048;
  ctx.createMediaStreamSource(stream).connect(an);
  const buf = new Float32Array(an.fftSize);
  heard = 0; quietSince = null;
  timer = setInterval(() => {
    an.getFloatTimeDomainData(buf);
    let e = 0; for (const v of buf) e += v * v;
    const rms = Math.sqrt(e / buf.length), now = performance.now() / 1000;
    if (rms > LEVEL) { heard += 0.2; quietSince = null; }
    else if (heard > 2) {
      quietSince ??= now;
      if (now - quietSince >= SILENCE_END) stop(true);
    }
  }, 200);
}
function stop(auto = false) {
  return new Promise(resolve => {
    if (!rec || rec.state !== "recording") return resolve({ error: "Kayıt yok." });
    clearInterval(timer); timer = null;
    rec.onstop = async () => {
      stream.getTracks().forEach(t => t.stop());
      ctx?.close().catch(() => {}); ctx = null;
      const blob = new Blob(chunks, { type: "audio/webm" });
      const url = URL.createObjectURL(blob);
      const name = "ElevenReader-" + new Date().toISOString().replace(/[:.]/g, "-") + ".webm";
      const r = await chrome.runtime.sendMessage({ to: "bg", cmd: "download", url, name, auto });
      rec = null; chunks = [];
      resolve(r);
    };
    rec.stop();
  });
}
chrome.runtime.onMessage.addListener((m, s, reply) => {
  if (m.to !== "rec") return;
  if (m.cmd === "status") { reply({ recording: !!rec && rec.state === "recording" }); return; }
  (m.cmd === "start" ? start(m.streamId).then(() => ({ ok: true })) : stop())
    .then(reply, e => reply({ error: e.message }));
  return true;
});
