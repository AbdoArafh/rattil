"use strict";
let lang = "ar";
try { lang = localStorage.getItem("lang") || "ar"; } catch { /* the window may not keep anything */ }
const LIGHT = "mushaf";  // the lossless template, for small files
const S = {about: null, id: null, rec: null, step: "review", draft: null, job: null, seen: null, kind: "wide", pick: {}, sound: null, reciter: null, range: null, still: null, open: new Set(), riwayah: "hafs", upload: null};
const $ = s => document.querySelector(s);

/* ---------- small helpers ---------- */
function t(key, values = {}) {
  let s = WORDS[lang][key] ?? key;
  for (const [k, v] of Object.entries(values)) s = s.replaceAll(`{${k}}`, v);
  return s;
}
const digits = x => lang === "ar" ? String(x).replace(/\d/g, d => "٠١٢٣٤٥٦٧٨٩"[d]).replace(".", "٫") : String(x);
const count = (key, n) => WORDS[lang][key][n === 1 ? 0 : n === 2 ? 1 : n < 11 ? 2 : 3].replace("{n}", digits(n));
function clock(s) {
  s = Math.max(0, s);
  const m = Math.floor(s / 60), r = Math.floor(s % 60);
  return digits(`${m}:${String(r).padStart(2, "0")}`);
}
const span = s => s < 60 ? count("second", Math.max(1, Math.round(s))) : count("minute", Math.round(s / 60));
const surah = n => S.about.surahs[n - 1][lang === "ar" ? 0 : 1];
const ayahs = (a, b) => a === b ? t("ayah", {a: digits(a)}) : t("ayahs", {a: digits(a), b: digits(b)});
const passage = p => `${surah(p.surah)}${lang === "ar" ? "،" : ","} ${ayahs(p.from, p.to)}`;
const title = r => r.passages.length ? r.passages.map(p => surah(p.surah)).filter((x, i, l) => l.indexOf(x) === i).join(lang === "ar" ? " و" : ", ") : r.title || t("untitled");

function h(tag, props = {}, ...kids) {
  const [name, ...cls] = tag.split("."), e = document.createElement(name || "div");
  if (cls.length) e.className = cls.join(" ");
  for (const [k, v] of Object.entries(props || {})) {
    if (v === null || v === undefined || v === false) continue;
    if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else if (k in e && k !== "list" && typeof v !== "string") e[k] = v;
    else e.setAttribute(k, v === true ? "" : v);
  }
  e.append(...kids.flat(9).filter(x => x !== null && x !== undefined && x !== false));
  return e;
}
function icon(d) {
  const s = document.createElementNS("http://www.w3.org/2000/svg", "svg"), p = document.createElementNS("http://www.w3.org/2000/svg", "path");
  s.setAttribute("viewBox", "0 0 20 20"); s.setAttribute("aria-hidden", "true"); p.setAttribute("d", d); s.append(p);
  return s;
}
const PLAY = "M5 2.5v15l12-7.5z", PAUSE = "M4 3h4.5v14H4zM11.5 3H16v14h-4.5z";

let hide;
function note(text, bad) {
  clearTimeout(hide);
  $("#note").textContent = text; $("#note").classList.toggle("bad", !!bad);
  hide = setTimeout(() => $("#note").textContent = "", bad ? 9000 : 5000);
}
async function call(path, body) {
  let r;
  try {
    r = await fetch("/api/" + path, body === undefined ? {} : {method: "POST", headers: {"X-Rattil": "1"}, body: JSON.stringify(body)});
  } catch { note(t("e_lost"), true); throw new Error("lost"); }
  const out = await r.json();
  if (!r.ok) { note(t("e_" + out.error), true); throw new Error(out.error); }
  return out;
}
const media = (...p) => "/media/" + [S.id, ...p].map(encodeURIComponent).join("/");

/* ---------- sound ---------- */
const player = new Audio(), now = {key: null, until: null};
function halt() { player.pause(); now.key = null; paint(); }
async function play(key, src, from = 0, until = null) {
  if (now.key === key) return halt();
  const url = new URL(src, location).href;
  now.key = key; now.until = until;
  if (player.src !== url) { player.src = url; }
  if (player.readyState < 1) await new Promise(ok => { player.onloadedmetadata = ok; player.onerror = ok; });
  if (now.key !== key) return;
  player.currentTime = from;
  player.play().catch(() => { note(t("e_missing"), true); halt(); });
  tick();
}
player.onended = halt;
function tick() {
  if (!now.key) return;
  if (now.until !== null && player.currentTime >= now.until) return halt();
  paint();
  requestAnimationFrame(tick);
}
function paint() {
  for (const b of document.querySelectorAll("[data-play]")) {
    const on = b.dataset.play === now.key;
    if (on !== b.classList.contains("on")) {
      b.classList.toggle("on", on);
      b.replaceChildren(icon(on ? PAUSE : PLAY)); b.setAttribute("aria-label", t(on ? "pause" : "play"));
    }
  }
  strip();
}
const playButton = (key, src, from, until) => h("button.play", {"data-play": key, "aria-label": t("play"), type: "button", onclick: () => play(key, src, from, until)}, icon(PLAY));

/* ---------- the drawing of the whole recording ---------- */
function kept() {
  if (S.rec.kept) return S.rec.kept;
  let out = S.draft.segments.filter(x => x.keep).map(x => [x.from, x.to]);
  for (const r of S.draft.repeats) if (r.cut) out = out.flatMap(([a, b]) => a < r.first && r.at < b ? [[a, r.first], [r.at, b]] : [[a, b]]);
  return out;
}
function strip() {
  const c = $("#wave");
  if (!c || !S.rec) return;
  const w = c.clientWidth, H = c.clientHeight, k = devicePixelRatio || 1;
  if (c.width !== Math.round(w * k)) { c.width = Math.round(w * k); c.height = Math.round(H * k); }
  const g = c.getContext("2d"), css = getComputedStyle(document.documentElement), probe = getComputedStyle(c);
  g.setTransform(k, 0, 0, k, 0, 0); g.clearRect(0, 0, w, H);
  const tile = colour("--tile"), gone = colour("--gone"), ask = css.getPropertyValue("--ask-mark").trim();
  const keep = kept(), data = S.rec.shape, D = S.rec.duration, n = Math.floor(w / 4), rtl = lang === "ar";
  const X = s => rtl ? w - s / D * w : s / D * w;
  const doubts = (S.draft?.segments || []).filter(x => question(x)).map(x => [x.from, x.to]);
  for (let i = 0; i < n; i++) {
    const a = Math.floor(i * data.length / n), b = Math.max(a + 1, Math.floor((i + 1) * data.length / n));
    const v = Math.max(...data.slice(a, b)) / 100, s = (i + .5) / n * D, hgt = Math.max(3, v * (H - 22));
    g.fillStyle = keep.some(([p, q]) => s >= p && s <= q) ? tile : gone;
    g.fillRect(X(s) - 1.4, (H - 14 - hgt) / 2 + 2, 2.8, hgt);
  }
  g.fillStyle = ask;
  for (const [a, b] of doubts) g.fillRect(Math.min(X(a), X(b)), H - 7, Math.max(6, Math.abs(X(b) - X(a))), 5);
  if (now.key && player.src.endsWith("/original.mp3")) { g.fillStyle = probe.color; g.fillRect(X(player.currentTime) - 1.5, 0, 3, H - 8); }
}
function colour(name) {  // light-dark() is resolved only on a real property
  const e = colour.e ||= document.body.appendChild(h("i", {style: "display:none"}));
  e.style.color = `var(${name})`;
  return getComputedStyle(e).color;
}
new ResizeObserver(() => strip()).observe($("#main"));
matchMedia("(prefers-color-scheme:dark)").addEventListener("change", strip);

/* ---------- progress ---------- */
const running = () => S.job?.state === "running";
const remaining = j => j.left === null ? t("guess") : j.left < 50 ? t("soon") : t("left", {n: span(j.left)});
const bar = (part, label) => h(".bar", {role: "progressbar", "aria-label": label, "aria-valuemin": "0", "aria-valuemax": "100", "aria-valuenow": String(Math.round(part * 100))}, h("i", {style: `width:${part * 100}%`}));
const percent = part => lang === "ar" ? digits(Math.floor(part * 100)) + "٪" : Math.floor(part * 100) + "%";
function update(el, part) {  // keep the element, so that the bar moves smoothly
  el.querySelector(".bar").setAttribute("aria-valuenow", String(Math.round(part * 100)));
  el.querySelector(".bar i").style.width = part * 100 + "%";
}
const stopButton = () => h("button.other", {onclick: () => call("stop", {})}, t("stop"));
function dock() {
  const d = $("#dock"), j = S.job, big = $(".work");
  document.title = running() ? `${percent(j.part)} ${t("w_" + j.what)}` : t("name");
  if (!running() || big) d.replaceChildren();
  if (!running()) return;
  if (big) {
    if (big.dataset.part === undefined) return;
    update(big, j.part);
    big.querySelector(".big").textContent = percent(j.part);
    big.querySelector(".left").textContent = remaining(j);
    big.querySelectorAll("li").forEach((l, i) => l.className = i < j.stage ? "did" : i === j.stage ? "now" : "");
    return;
  }
  if (!d.children.length) d.append(h("b"), bar(j.part, t("w_" + j.what)), h("b.time"), h("span.dim"), stopButton());
  update(d, j.part);
  const r = S.about.recordings.find(r => r.id === j.recording), [name, , pc, left] = d.children;
  name.textContent = t("w_" + j.what) + (r && r.id !== S.id ? ` (${title(r)})` : "");
  pc.textContent = percent(j.part); left.textContent = remaining(j);
}
function work(j) {
  return h(".work", {"data-part": ""}, h("h2", {}, t("w_" + j.what)), h("p.big.time", {}, percent(j.part)), bar(j.part, t("w_" + j.what)), h("p.left", {}, remaining(j)),
    h("ol", {}, j.stages.map((s, i) => h("li", {class: i < j.stage ? "did" : i === j.stage ? "now" : ""}, t("g_" + s)))), h("p.dim", {}, t("canLeave")), h("p", {}, stopButton()));
}
let timer = null;
async function watch() {
  clearTimeout(timer);
  let j;
  try { j = await (await fetch("/api/job")).json(); } catch { note(t("e_lost"), true); timer = setTimeout(watch, 3000); return; }
  const was = S.job;
  S.job = j;
  if (j?.state === "running") { dock(); timer = setTimeout(watch, 500); return; }
  dock();
  if (was?.state === "running") await finished(j);
}
async function finished(j) {
  S.about = await call("about");
  if (j.state === "failed") note(t("f_" + j.what), true);
  else if (j.state === "stopped") note(t("stopped"));
  else if (t("d_" + j.what)) note(t("d_" + j.what));
  if (j.recording === S.id) {
    if (j.what === "still" && j.state === "done") { S.still = {file: j.target, stamp: Date.now(), of: S.stillFor}; }
    if (j.what === "build" && j.state === "done") S.step = "sound";
    S.failed = j.state === "failed" ? j : null;
    await load(S.id, j.what === "still");
  } else side();
}
async function started(promise) {
  S.failed = null;
  S.job = await promise;
  dock();
  timer = setTimeout(watch, 300);
}

/* ---------- side ---------- */
function side() {
  const state = r => running() && S.job.recording === r.id && S.job.what === "listen" ? "s_work" : "s_" + r.state;
  $("#side").replaceChildren(
    h("p.mark", {role: "img", "aria-label": WORDS.ar.name}),
    h("button.new", {onclick: () => go(null)}, t("add")),
    h("h2", {}, t(S.about.recordings.length ? "yours" : "none")),
    h("ul", {}, S.about.recordings.map(r => h("li", {}, h("button", {"aria-current": r.id === S.id ? "page" : null, onclick: () => go(r.id)}, h("b", {}, title(r)),
      h("span", {}, r.passages.length === 1 ? ayahs(r.passages[0].from, r.passages[0].to) + (lang === "ar" ? "، " : ", ") : "", t(state(r))))))),
    h("p.foot", {}, h("button", {lang: lang === "ar" ? "en" : "ar", onclick: swap}, t("other"))));
}
function swap() {
  lang = lang === "ar" ? "en" : "ar";
  try { localStorage.setItem("lang", lang); } catch { /* not kept */ }
  $("#dock").replaceChildren();
  draw();
}
async function go(id) { halt(); S.id = id; S.rec = S.draft = S.failed = null; S.open.clear(); if (id) await load(id, false, true); else draw(); $("#main").focus(); }
async function load(id, quiet, first) {
  const rec = await call("recording/" + encodeURIComponent(id));
  if (id !== S.id) return;
  S.rec = rec;
  S.draft = rec.segments ? structuredClone({segments: rec.segments, repeats: rec.repeats}) : {segments: [], repeats: []};
  if (first) {
    S.step = rec.state === "ready" ? "video" : "review"; S.kind = "wide"; S.still = S.range = null; S.reciter = rec.video.reciter;
    S.sound = rec.video.sound || "clean"; S.pick = {wide: rec.video.template || "blue_minarets", vertical: "rain_glass"};
    if (!S.reciter) S.reciter = remembered();
  }
  if (rec.state !== "ready") S.step = "review";
  const top = $("#main").scrollTop;
  draw();
  if (quiet) $("#main").scrollTop = top;
}
function remembered() { try { return localStorage.getItem("reciter") || ""; } catch { return ""; } }

/* ---------- pages ---------- */
function draw() {
  document.documentElement.lang = lang; document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
  side();
  $("#main").replaceChildren(h(".page", {}, S.id ? S.rec ? recording() : null : S.upload ? uploading() : adding()));
  dock(); paint();
}
function adding() {
  const file = h("input", {type: "file", accept: "audio/*,video/*,.mp3,.m4a,.wav,.ogg,.opus,.aac,.flac,.amr", hidden: true, onchange: e => e.target.files[0] && send(e.target.files[0])});
  const box = h("section.drop", {
    ondragover: e => { e.preventDefault(); box.classList.add("over"); }, ondragleave: () => box.classList.remove("over"),
    ondrop: e => { e.preventDefault(); box.classList.remove("over"); if (e.dataTransfer.files[0]) send(e.dataTransfer.files[0]); }},
    h("h1", {}, t("addTitle")), h("p", {}, t("addText")),
    h(".row", {}, h(".field", {}, h("label", {for: "riwayah"}, t("riwayah")),
      h("select", {id: "riwayah", onchange: e => S.riwayah = e.target.value}, S.about.riwayat.map(r => h("option", {value: r, selected: r === S.riwayah}, t("r_" + r))))),
      h("button.main", {onclick: () => file.click(), disabled: running()}, t("pick"))), h("p", {}, t("riwayahNote")), file, waves());
  return [
    box, h("ol.how", {}, [1, 2, 3].map(i => h("li", {}, h("b", {}, t("how" + i)), h("span.dim", {}, t(`how${i}t`)))))];
}
function waves() {  // a drawn recitation: phrases that rise and fade, with breaths between them
  const n = 150, s = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  s.setAttribute("viewBox", "0 0 900 88"); s.setAttribute("preserveAspectRatio", "none"); s.setAttribute("aria-hidden", "true");
  let d = "";
  for (let i = 0; i < n; i++) {
    const p = i % 25 / 25, v = p > .84 ? .04 : Math.sin(Math.PI * p / .84) ** .7 * (.55 + .45 * Math.abs(Math.sin(i * 1.7) * Math.cos(i * .61)));
    d += `M${i * 6 + 3} ${88 - v * 80}V88`;
  }
  const p = document.createElementNS("http://www.w3.org/2000/svg", "path");
  p.setAttribute("d", d); p.setAttribute("stroke", "currentColor"); p.setAttribute("stroke-width", "3.4"); s.append(p);
  return s;
}
function send(file) {
  const x = new XMLHttpRequest();
  S.upload = {part: 0};
  x.open("POST", `/api/add?name=${encodeURIComponent(file.name)}&riwayah=${S.riwayah}`);
  x.setRequestHeader("X-Rattil", "1");
  x.upload.onprogress = e => { if (S.upload && e.lengthComputable) { S.upload.part = e.loaded / e.total; const w = $(".work"); if (w) { update(w, S.upload.part); w.querySelector(".big").textContent = percent(S.upload.part); } } };
  x.onload = async () => {
    S.upload = null;
    let out = {error: "lost"};
    try { out = JSON.parse(x.responseText); } catch { /* shown below */ }
    if (x.status !== 200) { note(t("e_" + out.error), true); if (!S.id) draw(); return; }
    S.about = await call("about"); S.job = S.about.job;
    await go(out.id); watch();
  };
  x.onerror = () => { S.upload = null; note(t("e_lost"), true); if (!S.id) draw(); };
  x.send(file);
  draw();
}
const uploading = () => h(".work", {}, h("h2", {}, t("uploading")), h("p.big.time", {}, percent(S.upload.part)), bar(S.upload.part, t("uploading")));

function recording() {
  const r = S.rec, j = running() && S.job.recording === r.id && ["listen", "build"].includes(S.job.what) ? S.job : null;
  const head = h("header.top", {}, h("div", {}, h("h1", {}, title(r)), h("p.dim", {}, [...r.passages.map(p => r.passages.length > 1 ? passage(p) : ayahs(p.from, p.to)), t("r_" + r.riwayah), clock(r.duration)].join(" · "))));
  if (j) return [head, work(j)];
  const failed = S.failed ? h(".ask", {}, h("span", {}, t("f_" + S.failed.what)), h("details", {}, h("summary", {}, t("why")), h("pre", {dir: "ltr", style: "white-space:pre-wrap;font-size:14px"}, S.failed.log.join("\n")))) : null;
  if (r.state === "new") return [head, failed, h("p", {style: "margin-top:20px"}, h("button.main", {disabled: running(), onclick: () => started(call("listen/" + encodeURIComponent(r.id), {riwayah: r.riwayah})).then(draw)}, t("relisten")))];
  const tabs = h(".steps", {role: "tablist"}, ["review", "sound", "video"].map((s, i) => h("button", {role: "tab", "aria-selected": String(S.step === s), disabled: s !== "review" && r.state !== "ready", onclick: () => { halt(); S.step = s; draw(); }}, t("step" + (i + 1)))));
  return [head, tabs, failed, {review, sound, video}[S.step]()];
}

/* ---------- review ---------- */
function question(x) {
  if (x.done) return "";
  if (x.kind === "quran" && x.keep && x.weak?.length) return t("weak", {l: x.weak.map(w => digits(w.split(":")[1])).join(lang === "ar" ? "، " : ", ")});
  if (x.kind === "fatiha" && x.again) return t("again");
  if (x.kind === "unknown" && !x.sure) return t("gap");
  return "";
}
const span2 = (a, b) => h("span.time.dim", {}, h("bdi", {}, clock(a)), " – ", h("bdi", {}, clock(b)));
function label(x) {
  if (x.kind === "quran") return x.content.map(c => { const [s, r] = c.split(":"), [a, b] = r.split("-").map(Number); return passage({surah: +s, from: a, to: b || a}); }).join(" · ");
  if (x.kind === "fatiha") return t(x.again ? "k_again" : "k_fatiha");
  const of = ["basmala", "taawwudh"].includes(x.kind) && x.content ? surah(+x.content[0].split(":")[0]) : "";
  return t("k_" + x.kind) + (of ? (lang === "ar" ? "، " : ", ") + of : "");
}
function choice(on, yes, no, set) {
  return h(".switch", {role: "group"}, h("button", {type: "button", "aria-pressed": String(on), onclick: () => set(true)}, yes), h("button.no", {type: "button", "aria-pressed": String(!on), onclick: () => set(false)}, no));
}
function review() {
  const r = S.rec, src = media("original.mp3"), D = S.draft;
  const wave = h(".strip", {onclick: e => { const b = wave.getBoundingClientRect(), f = (e.clientX - b.left) / b.width; now.key = null; play("wave", src, (lang === "ar" ? 1 - f : f) * r.duration); }}, h("canvas", {id: "wave", role: "img", "aria-label": t("wave")}));
  const key = h(".key", {}, h("span", {style: "--c:var(--tile)"}, t("kept")), h("span", {style: "--c:var(--gone)"}, t("cut")), D.segments.some(question) && h("span", {style: "--c:var(--ask-mark)"}, t("asks")), h("bdi", {}, t("wave")));
  if (!r.segments) return [wave, key, h("p.empty", {}, t("approved"))];
  const change = () => { const m = $("#main"), y = m.scrollTop; draw(); m.scrollTop = y; };
  const n = D.segments.filter(question).length, items = [];
  let quiet = [];
  const flush = () => {
    if (!quiet.length) return;
    const list = quiet, id = "q" + list[0].from; quiet = [];
    items.push(h("li", {}, h("details.fold", {open: S.open.has(id), ontoggle: e => S.open[e.target.open ? "add" : "delete"](id)}, h("summary", {}, t("between", {t: span(list.reduce((a, x) => a + x.to - x.from, 0))})),
      h("ul.inner", {}, list.map(x => h("li", {}, playButton("s" + x.from, src, x.from, x.to), h("span", {}, label(x)), span2(x.from, x.to)))))));
  };
  for (const x of D.segments) {
    if (!x.keep && !question(x) && !x.content) { quiet.push(x); continue; }
    if (x.kind === "ameen" && !x.keep) { quiet.push(x); continue; }
    flush();
    const q = question(x), id = "e" + x.kind + D.segments.indexOf(x);
    items.push(h("li", {class: x.keep ? "" : "off"},
      h(".part", {}, playButton("s" + x.from, src, x.from, x.to),
        h("div", {}, h("h3", {}, label(x)), x.words && x.kind === "quran" ? h("p", {class: "quran " + r.riwayah, dir: "rtl", lang: "ar", translate: "no"}, x.words.filter(Boolean).join(" … ")) : null),
        span2(x.from, x.to), x.content ? choice(x.keep, t("keepIt"), t("cutIt"), v => { x.keep = v; x.done = true; change(); }) : null),
      q ? h(".ask", {}, h("span", {}, q), h("button.link", {onclick: () => { x.done = true; change(); }}, lang === "ar" ? "تأكدت" : "It is right")) : null,
      x.keep && x.kind !== "ameen" ? h("details.fold", {open: S.open.has(id), ontoggle: e => S.open[e.target.open ? "add" : "delete"](id)}, h("summary", {}, t("limits")), h(".edges", {}, edge(x, "from"), edge(x, "to"))) : null));
  }
  flush();
  const again = D.repeats.filter(x => x.whole);
  const length = kept().reduce((a, [p, q]) => a + q - p, 0);
  return [wave, key, h("h2", {style: "margin-bottom:14px"}, n ? count("places", n) : t("clear")), h("ol.parts", {}, items),
    again.length ? h("details.fold", {style: "margin-top:16px", open: S.open.has("again"), ontoggle: e => S.open[e.target.open ? "add" : "delete"]("again")}, h("summary", {}, t("repeats", {n: digits(again.length)})), h("p.dim", {}, t("repeatsNote")),
      h("ul.inner", {}, again.map(x => { const [s, a] = x.ayah.split(":"); return h("li", {}, playButton("r" + x.first, src, Math.max(0, x.first - 1), x.at + 5), h("span", {}, t("repeatRow", {s: surah(+s), a: t("ayah", {a: digits(a)})}), " ", h("bdi.time.dim", {}, clock(x.first))), choice(!x.cut, t("keepBoth"), t("cutFirst"), v => { x.cut = !v; change(); })); }))) : null,
    h(".done", {}, h("p", {}, t("length", {t: clock(length)})), h("button.main", {disabled: running() || !length, onclick: () => started(call("build/" + encodeURIComponent(r.id), D)).then(draw)}, t(r.state === "ready" ? "redo" : "go")))];

  function edge(x, side) {
    const i = D.segments.indexOf(x), low = side === "from" ? (D.segments[i - 1]?.to ?? 0) : x.from + 1, high = side === "to" ? (D.segments[i + 1]?.from ?? r.duration) : x.to - 1;
    const move = d => {
      const near = side === "from" ? D.segments[i - 1] : D.segments[i + 1];
      let v = x[side] + d;
      if (near && !near.keep && (side === "from" ? v < near.to : v > near.from)) { // take from or give to the removed part next to it
        if (side === "from") near.to = Math.max(near.from + .1, v); else near.from = Math.min(near.to - .1, v);
        v = side === "from" ? Math.max(v, near.to) : Math.min(v, near.from);
      } else v = Math.min(Math.max(v, low), high);
      x[side] = +v.toFixed(2); halt(); change();
    };
    const from = side === "from" ? x.from : Math.max(x.from, x.to - 4), to = side === "from" ? Math.min(x.to, x.from + 4) : x.to;
    return h(".edge", {}, h("span", {}, t(side === "from" ? "begin" : "end")), h("button.step", {type: "button", "aria-label": t("earlier"), title: t("earlier"), onclick: () => move(-.1)}, "−"), h("bdi.time", {dir: "ltr"}, digits(x[side].toFixed(1))),
      h("button.step", {type: "button", "aria-label": t("later"), title: t("later"), onclick: () => move(.1)}, "+"), playButton(side + i, src, from, to));
  }
}

/* ---------- sound ---------- */
const KINDS = ["original", "clean", "strong"];
function sound() {
  const r = S.rec;
  if (!S.about.clean) { S.sound = "original"; return h(".ask", {}, t("noClean")); }
  if (!r.samples && !running() && S.failed?.what !== "samples") started(call("samples/" + encodeURIComponent(r.id), {})).then(draw).catch(() => {});
  const mine = running() && S.job.what === "samples" && S.job.recording === r.id;
  return [h("h2", {}, t("soundTitle")), h("p.dim", {style: "margin-bottom:20px"}, t("soundNote")), mine ? work(S.job) :
    [h("ul.sounds", {}, KINDS.map(k => h("li", {}, r.samples ? playButton("v" + k, media("sample", k)) : h("span"), h("div", {}, h("h3", {}, t("v_" + k)), h("p.dim", {}, t(`v_${k}_t`))),
      h("button", {class: S.sound === k ? "main" : "other", "aria-pressed": String(S.sound === k), onclick: () => { S.sound = k; draw(); }}, t(S.sound === k ? "chosen" : "choose"))))),
    !r.samples && h("button.other", {disabled: running(), onclick: () => started(call("samples/" + encodeURIComponent(r.id), {})).then(draw)}, t("prepare")), " ",
    h("button.main", {onclick: () => { halt(); S.step = "video"; draw(); }}, t("next"))]];
}

/* ---------- video ---------- */
function video() {
  const r = S.rec, kind = S.kind, T = S.about.templates[kind], pick = S.pick[kind], list = r.ayahs.filter(a => a.surah !== 1 || r.passages.length === 0);
  S.range ||= shortest(list);
  let [i, j] = S.range;
  const last = [...list.keys()].filter(k => k >= i && list[k].surah === list[i].surah);
  if (!last.includes(j)) j = S.range[1] = i;
  const [start, end] = i === j ? list[i].alone : [list[i].start, list[j].end], clip = end - start, ref = `${list[i].surah}:${list[i].ayah}-${list[j].ayah}`, want = () => JSON.stringify([kind, pick, kind === "vertical" && ref, S.reciter]);
  const still = S.still?.of === want() ? media("videos", S.still.file) + "?" + S.still.stamp : null;
  const name = x => x[lang === "ar" ? 1 : 2];
  const body = extra => ({kind, template: pick, sound: S.sound, reciter: S.reciter, ayahs: ref, ...extra});
  const make = extra => { try { localStorage.setItem("reciter", S.reciter); } catch { /* not kept */ } return started(call("video/" + encodeURIComponent(r.id), body(extra))).then(() => { S.stillFor = want(); const y = $("#main").scrollTop; draw(); $("#main").scrollTop = y; }); };
  const opt = (k, on) => h("option", {value: String(k), selected: on}, (r.passages.length > 1 ? surah(list[k].surah) + " " : "") + digits(list[k].ayah));
  const named = () => {
    if (S.reciter.trim()) return true;
    const box = $("#reciter"); $("#need").textContent = t("e_reciter"); box.setAttribute("aria-invalid", "true"); box.focus();
    return false;
  };
  const redraw = () => { const m = $("#main"), y = m.scrollTop; draw(); m.scrollTop = y; };
  const doing = running() && S.job.recording === r.id && S.job.what === "still";
  return [h(".studio", {},
    h("section", {}, h(".band", {}, h("div", {}, h("h2", {}, t(kind)), h("p.dim", {}, t(kind + "Note"))), h(".switch", {role: "group"}, ["wide", "vertical"].map(k => h("button", {"aria-pressed": String(k === kind), onclick: () => { S.kind = k; draw(); }}, t(k))))),
      h(".gallery." + kind, {}, T.map(x => h("button", {"aria-pressed": String(x[0] === pick), onclick: () => { S.pick[kind] = x[0]; redraw(); }}, h("img", {src: `/ui/previews/${x[0]}.jpg`, alt: "", loading: "lazy"}), name(x), x[0] === LIGHT ? h("span.tag", {}, t("light")) : null)))),
    h("section.desk", {},
      h("figure", {class: kind}, h("img", {src: still || `/ui/previews/${pick}.jpg`, alt: name(T.find(x => x[0] === pick) || T[0])})),
      h(".band", {}, h("h3", {}, name(T.find(x => x[0] === pick) || T[0])), h("button.link", {disabled: running(), onclick: () => make({still: true})}, t("tryIt"))),
      pick === LIGHT ? h("p.dim", {}, t("lightNote")) : null,
      doing ? bar(S.job.part, t("w_still")) : null,
      kind === "vertical" ? [h(".two", {}, h(".field", {}, h("label", {for: "a"}, t("from")), h("select", {id: "a", onchange: e => { S.range = [+e.target.value, Math.max(+e.target.value, j)]; redraw(); }}, [...list.keys()].map(k => opt(k, k === i)))),
        h(".field", {}, h("label", {for: "b"}, t("to")), h("select", {id: "b", onchange: e => { S.range = [i, +e.target.value]; redraw(); }}, last.map(k => opt(k, k === j))))),
        h("p", {class: "said quran " + r.riwayah, dir: "rtl", lang: "ar", translate: "no"}, list.slice(i, j + 1).map(a => a.text + " " + String(a.ayah).replace(/\d/g, d => "٠١٢٣٤٥٦٧٨٩"[d])).join(" ")),
        h(".band", {}, h("p", {}, t("clip", {t: span(clip)})), playButton("clip", media("quran-only.mp3"), start, end)), clip > 90 ? h("p.dim", {}, t("long")) : null] : null,
      h(".field", {}, h("label", {for: "reciter"}, t("reciter")), h("input", {type: "text", id: "reciter", maxLength: 60, value: S.reciter, placeholder: t("reciterHint"), required: true, "aria-describedby": "need", oninput: e => { S.reciter = e.target.value; e.target.removeAttribute("aria-invalid"); $("#need").textContent = ""; }}), h("p.need", {id: "need", role: "alert"})),
      h(".band", {}, h("p", {}, t("soundIs", {s: t("v_" + S.sound)})), h("button.link", {onclick: () => { S.step = "sound"; draw(); }}, t("change"))),
      h("button.main", {disabled: running(), onclick: () => named() && make({})}, t(kind === "wide" ? "makeWide" : "makeVertical")))),
    h("section.made", {}, h(".band", {style: "margin-bottom:12px"}, h("h2", {}, t("made")), r.videos.length ? h("button.link", {onclick: () => call("reveal/" + encodeURIComponent(r.id), {})}, t("show")) : null),
      r.videos.length ? h("ul", {}, r.videos.map(v => h("li", {}, h("div", {}, h("h3", {}, v.ayahs ? `${t("vertical")}${lang === "ar" ? "،" : ","} ${passage(range(v.ayahs))}` : t("wide")), h("p.dim", {}, look(v), t("mb", {n: digits(Math.max(1, Math.round(v.size / 1e6)))}))),
        h("button.other", {onclick: () => call("reveal/" + encodeURIComponent(r.id), {file: v.file})}, t("watch"))))) : h("p.empty", {}, t("madeNone")))];
}
function range(x) { const [s, r] = x.split(":"), [a, b] = r.split("-").map(Number); return {surah: +s, from: a, to: b || a}; }
function look(v) {
  const x = [...S.about.templates.wide, ...S.about.templates.vertical].sort((a, b) => b[0].length - a[0].length).find(x => v.file.replace(/\.mp4$/, "").endsWith("-" + x[0]));
  return x ? x[lang === "ar" ? 1 : 2] + " · " : "";
}
function shortest(list) {  // a first suggestion: one ayah, or a few that follow, of about half a minute
  let best = [0, 0], off = 1e9;
  for (let i = 0; i < list.length; i++) for (let j = i; j < Math.min(list.length, i + 3); j++) {
    if (list[i].surah !== list[j].surah) break;
    const d = Math.abs(list[j].end - list[i].start - 32);
    if (d < off) { off = d; best = [i, j]; }
  }
  return best;
}

/* ---------- start ---------- */
(async () => {
  S.about = await call("about"); S.job = S.about.job;
  draw();
  if (S.job?.state === "running") { await go(S.job.recording); watch(); }
})();
