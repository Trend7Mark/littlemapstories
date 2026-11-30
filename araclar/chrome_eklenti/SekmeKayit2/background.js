// One click on the toolbar icon starts recording the current tab, a second click stops and downloads.
// The recording state lives in the offscreen document (the service worker can be put to sleep
// during a long recording and would forget it), so every click first asks the recorder.
async function ensureOffscreen() {
  const ctx = await chrome.runtime.getContexts({ contextTypes: ["OFFSCREEN_DOCUMENT"] });
  if (ctx.length) return;
  await chrome.offscreen.createDocument({ url: "recorder.html", reasons: ["USER_MEDIA"], justification: "Sekme sesini kaydet." });
}
async function badge(text, color) {
  await chrome.action.setBadgeText({ text });
  if (color) await chrome.action.setBadgeBackgroundColor({ color });
}
chrome.action.onClicked.addListener(async tab => {
  try {
    await ensureOffscreen();
    const st = await chrome.runtime.sendMessage({ to: "rec", cmd: "status" });
    if (st?.recording) {
      await badge("...", "#555");
      const r = await chrome.runtime.sendMessage({ to: "rec", cmd: "stop" });
      if (r?.error) throw new Error(r.error);
      await badge("", null);
      return;
    }
    let streamId;
    try { streamId = await chrome.tabCapture.getMediaStreamId({ targetTabId: tab.id }); }
    catch (e) {
      if (/active stream/i.test(e.message)) throw new Error("Bu sekme başka bir kayıt tarafından tutuluyor. Eski eklentiyi kapat, sekmeyi yenile (F5) ve tekrar dene.");
      throw e;
    }
    const r = await chrome.runtime.sendMessage({ to: "rec", cmd: "start", streamId });
    if (r?.error) throw new Error(r.error);
    await badge("REC", "#c62828");
  } catch (e) {
    await badge("!", "#c62828");
    console.error(e.message);
  }
});
chrome.runtime.onMessage.addListener((m, s, reply) => {
  if (m.to !== "bg" || m.cmd !== "download") return;
  chrome.downloads.download({ url: m.url, filename: m.name, saveAs: false, conflictAction: "uniquify" })
    .then(async id => { if (m.auto) await badge("✓", "#2e7d32"); reply({ id }); }, e => reply({ error: e.message }));
  return true;
});
