// Online teleprompter (tools/scrollcast/build.py). The script and the settings never leave the browser.
(() => {
  const $ = (id) => document.getElementById(id);
  const T = JSON.parse($("ui").textContent);
  const box = $("script"), stage = $("stage"), pane = $("pane"), text = $("scroll"), bar = $("bar"), count = $("count3");
  const RANGE = { speed: [60, 260, 10], size: [4, 18, 1], width: [40, 100, 5] };
  const KEY = "prompter";

  const store = {
    read() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; } },
    write() {
      const script = box.value === box.defaultValue ? "" : box.value;
      try { localStorage.setItem(KEY, JSON.stringify({ ...set, script })); } catch { /* private window: nothing is kept */ }
    },
  };
  const { script, ...saved } = store.read();
  const set = { speed: 140, size: 8, width: 80, mirror: false, countdown: true, ...saved };
  if (script) box.value = script;

  let words = 0;     // in the script
  let y = 0;         // how far the text has moved up, in pixels
  let end = 1;       // y when the last line reaches the reading line
  let line = 0;      // height of a line
  let running = false, last = 0, timer = 0, idle = 0, grip = null, lock = null;

  const clock = (seconds) => {
    const s = Math.round(seconds), minutes = Math.floor(s / 60);
    return minutes ? `${minutes} min ${String(s % 60).padStart(2, "0")} s` : `${s} s`;
  };
  const duration = () => (words / set.speed) * 60;

  // Words as they are spoken, also in the scripts that put no space between them (Chinese, Japanese, Thai).
  const splitter = Intl.Segmenter && new Intl.Segmenter(undefined, { granularity: "word" });
  const countWords = (script) => (splitter
    ? [...splitter.segment(script)].filter((part) => part.isWordLike).length
    : script.split(/\s+/).filter(Boolean).length);

  // ---------- Settings ----------

  function apply() {
    for (const name of ["speed", "size", "width"]) $(name).value = set[name];
    for (const name of ["mirror", "countdown"]) $(name).checked = set[name];
    $("speed-now").textContent = $("speed-stage").textContent = `${set.speed} ${T.unit}`;
    $("width-now").textContent = `${set.width} %`;
    $("size-now").textContent = set.size;
    $("flip").setAttribute("aria-pressed", set.mirror);
    pane.classList.toggle("mirror", set.mirror);
    stage.style.setProperty("--size", set.size);
    stage.style.setProperty("--width", `${set.width}%`);
    words = countWords(box.value);
    $("count").textContent = T.count.replace("{words}", words).replace("{time}", clock(duration()));
    $("start").disabled = !words;
    $("left").textContent = T.left.replace("{time}", clock((1 - y / end) * duration()));
  }
  function change(name, value) {
    const [min, max] = RANGE[name] || [];
    set[name] = RANGE[name] ? Math.min(max, Math.max(min, value)) : value;
    apply();
    store.write();
  }
  const step = (name, way) => change(name, set[name] + way * RANGE[name][2]);

  // ---------- The text on the stage ----------

  function draw() {
    text.style.transform = `translate3d(-50%, ${-y - line / 2}px, 0)`;
    $("progress").value = y / end;
    const left = T.left.replace("{time}", clock((1 - y / end) * duration()));
    if ($("left").textContent !== left) $("left").textContent = left;
  }
  function go(to) {
    y = Math.min(end, Math.max(0, to));
    draw();
  }
  function measure() {  // Another size, width or screen: stay at the same place in the text.
    const part = y / end;
    line = parseFloat(getComputedStyle(text).lineHeight);
    end = Math.max(text.offsetHeight - line, 1);
    go(part * end);
  }
  function frame(now) {
    if (!running) return;
    const elapsed = Math.min(now - last, 100) / 1000;  // No jump after a pause of the browser itself.
    last = now;
    if (!grip?.moved) go(y + (end / duration()) * elapsed);
    if (y >= end) pause(); else requestAnimationFrame(frame);
  }

  // ---------- Play, pause ----------

  const active = () => running || !count.hidden;
  function show() {  // The buttons leave the screen while the text moves.
    stage.classList.remove("quiet");
    clearTimeout(idle);
    if (active()) idle = setTimeout(() => stage.classList.add("quiet"), 2500);
  }
  function state() {
    const button = $("play");
    button.setAttribute("aria-label", active() ? T.pause : T.play);
    button.classList.toggle("on", active());
    show();
  }
  function run() {
    running = true;
    last = performance.now();
    requestAnimationFrame(frame);
  }
  function tick(n) {
    count.hidden = !n;
    count.textContent = n || "";
    if (n) timer = setTimeout(tick, 1000, n - 1); else run();
  }
  function play() {
    if (y >= end) go(0);
    if (set.countdown && y === 0) tick(3); else run();
    state();
  }
  function pause() {
    running = false;
    clearTimeout(timer);
    count.hidden = true;
    state();
  }
  const toggle = () => (active() ? pause() : play());

  async function keepAwake() {  // The screen stays on while the stage is open.
    try {
      if (lock && !lock.released) return;
      lock = await navigator.wakeLock?.request("screen");
      if (!stage.open) lock?.release();
    } catch { /* low battery: the browser refuses */ }
  }

  async function open() {
    store.write();
    text.textContent = box.value.trim();
    y = 0;
    try { await document.documentElement.requestFullscreen?.({ navigationUI: "hide" }); } catch { /* the window will do */ }
    stage.showModal();
    stage.focus();
    measure();
    keepAwake();
    play();
  }
  stage.addEventListener("close", () => {
    pause();
    lock?.release();
    if (document.fullscreenElement) document.exitFullscreen();
  });
  document.addEventListener("fullscreenchange", () => {
    if (!document.fullscreenElement && stage.open) stage.close();
  });
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "visible" && stage.open) keepAwake();
  });
  new ResizeObserver(() => stage.open && measure()).observe(text);

  // ---------- Buttons, keys, finger ----------

  const ACTIONS = {
    play: toggle, slower: () => step("speed", -1), faster: () => step("speed", 1), smaller: () => step("size", -1),
    larger: () => step("size", 1), flip: () => change("mirror", !set.mirror), restart: () => { pause(); go(0); },
    close: () => stage.close(),
  };
  for (const [id, action] of Object.entries(ACTIONS)) $(id).addEventListener("click", action);
  const back = () => go(y - 3 * line), forward = () => go(y + 3 * line);
  const KEYS = {
    " ": toggle, Enter: toggle, ArrowUp: ACTIONS.faster, ArrowDown: ACTIONS.slower, ArrowLeft: back, ArrowRight: forward,
    PageUp: back, PageDown: forward, Home: ACTIONS.restart, "+": ACTIONS.larger, "=": ACTIONS.larger, "-": ACTIONS.smaller,
    m: ACTIONS.flip, M: ACTIONS.flip,
  };
  stage.addEventListener("keydown", (e) => {
    const onButton = e.target.closest("button") && (e.key === " " || e.key === "Enter");
    if (!KEYS[e.key] || onButton || e.ctrlKey || e.metaKey || e.altKey) return;
    e.preventDefault();
    KEYS[e.key]();
    show();
  });

  // A tap pauses; a finger that moves drags the text.
  pane.addEventListener("pointerdown", (e) => {
    grip = { from: e.clientY, y, moved: false };
    pane.setPointerCapture(e.pointerId);
  });
  pane.addEventListener("pointermove", (e) => {
    if (!grip) return show();
    const moved = grip.from - e.clientY;
    if (Math.abs(moved) > 8) grip.moved = true;
    if (grip.moved) go(grip.y + moved);
  });
  pane.addEventListener("pointerup", () => {
    if (grip && !grip.moved) toggle();
    grip = null;
  });
  pane.addEventListener("pointercancel", () => { grip = null; });
  pane.addEventListener("wheel", (e) => go(y + e.deltaY), { passive: true });
  for (const type of ["pointermove", "click"]) bar.addEventListener(type, show);

  box.addEventListener("input", () => { apply(); store.write(); });
  box.addEventListener("focus", () => { if (box.value === box.defaultValue) box.select(); });
  for (const name of ["speed", "size", "width"]) $(name).addEventListener("input", (e) => change(name, Number(e.target.value)));
  for (const name of ["mirror", "countdown"]) $(name).addEventListener("change", (e) => change(name, e.target.checked));
  $("start").addEventListener("click", open);
  apply();
})();
