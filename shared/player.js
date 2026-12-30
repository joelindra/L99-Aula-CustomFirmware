"use strict";

// R2 screen coordinates and frame ordering are shared across themes.
const $ = selector => document.querySelector(selector);
const all = selector => [...document.querySelectorAll(selector)];
const {home, scene} = document.body.dataset;
const canvas = $("#display");
const context = canvas.getContext("2d");
const langs = all("[data-lang]").map(button => button.dataset.lang);
const images = {};
const presets = [0, 5, 10, 15, 30, 60, 120, 300];
const titles = {
  home:"Home", fold:"Folding", folded:"Folded", expand:"Expanding",
  timer:"Timer", scene:"Animation", menu:"Menu", language:"Language"
};
let language = langs[0] || "EN";
let mode = "home", delay = 10, started = 0, tick = 0;
const controls = all("button");
controls.forEach(button => button.disabled = true);

function enter(view) {
  clearTimeout(tick);
  mode = view;
  started = performance.now();
  canvas.dataset.view = view;
  $("#times").hidden = view !== "timer";
  $("#toggle").textContent = ["folded","fold","scene"].includes(view) ? "Expand" : "Fold";
  all("[data-mode]").forEach(el => el.setAttribute("aria-pressed", el.dataset.mode === view));
  all("[data-sec]").forEach(el => el.setAttribute("aria-pressed", Number(el.dataset.sec) === delay));
  $("#status").textContent = [titles[mode], language, delay ? delay+" seconds" : "Timer off"].join("  /  ");
  draw();
}

function pickLanguage(code) {
  language = code;
  all("[data-lang]").forEach(el => el.setAttribute("aria-pressed", el.dataset.lang === code));
  enter(mode === "language" ? "home" : mode);
}

function setDelay(seconds) {
  delay = seconds;
  enter("timer");
}

function toggle() {
  if (mode !== "fold" && mode !== "expand") {
    enter(mode === "folded" || mode === "scene" ? "expand" : "fold");
  }
}

function tap(x, y) {
  const hit = (left, top, right, bottom) =>
    x >= left && y >= top && x <= right && y <= bottom;
  if (mode === "scene") return enter("folded");
  if (mode === "timer") {
    if (hit(12,414,307,474)) return enter("home");
    presets.forEach((seconds, i) => {
      const u = 16 + 148*(i%2), v = 126 + 62*Math.floor(i/2);
      if (hit(u,v,u+139,v+51)) setDelay(seconds);
    });
    return;
  }
  if (mode === "menu" || mode === "language") {
    if (hit(0,28,110,78)) return enter(mode === "menu" ? "home" : "menu");
    if (mode === "menu" && hit(13,370,305,414)) return enter("language");
    if (mode === "language" && hit(15,94,306,197)) return pickLanguage(langs[y<146 ? 0 : 1]);
    return;
  }
  if (mode === "fold" || mode === "expand") {
    if (y <= 60) enter("home");
    return;
  }
  if (hit(218,352,311,381)) return enter("timer");
  if (hit(100,352,216,381) || (mode === "folded" && y >= 382)) return toggle();
  if (langs.length && hit(21,69,81,138)) enter("menu");
}

function draw() {
  const t = performance.now() - started;
  const moving = mode === "fold" || mode === "expand";
  if (moving && t >= 400) return enter(mode === "fold" ? "folded" : "home");
  if (mode === "folded" && delay && t >= delay*1000) return enter("scene");
  if (mode === "timer") {
    context.drawImage(images.Timer,0,0);
    [...String(delay).padStart(3,"0")].forEach((digit,i) =>
      context.drawImage(images.Digits,11*Number(digit),0,11,17,209+11*i,382,11,17));
    return;
  }
  const loop = Math.floor(t/100)%32;
  if (mode === "scene") {
    context.drawImage(images[scene],0,480*loop,320,480,0,0,320,480);
  } else {
    const prefix = mode === "menu" ? "Menu" : mode === "language" ? "Language" : "Home";
    context.drawImage(images[langs.length ? prefix+"-"+language : home],0,0);
    if (!moving && mode !== "folded") return;
    const frame = moving ? (mode === "fold" ? 0 : 40)+Math.floor(t/50) : 8+loop;
    context.drawImage(images.Strips,0,124*frame,320,124,0,352,320,124);
  }
  const interval = moving ? 50 : 100;
  tick = setTimeout(draw, Math.ceil(interval - t%interval));
}

function init() {
  controls.forEach(button => button.disabled = false);
  for (const seconds of presets) {
    const button = document.createElement("button");
    button.dataset.sec = seconds;
    button.textContent = seconds ? seconds+" s" : "Off";
    button.onclick = () => setDelay(seconds);
    $("#times").append(button);
  }
  $("#toggle").onclick = toggle;
  all("[data-mode]").forEach(el => el.onclick = () => enter(el.dataset.mode));
  all("[data-lang]").forEach(el => el.onclick = () => pickLanguage(el.dataset.lang));
  canvas.onclick = event => {
    const r = canvas.getBoundingClientRect();
    tap(Math.floor((event.clientX-r.left)*320/r.width), Math.floor((event.clientY-r.top)*480/r.height));
  };
  enter("home");
}

const files = new Set([home, scene, "Digits", "Timer", "Strips"]);
for (const lang of langs) {
  for (const prefix of ["Home","Menu","Language"]) files.add(prefix+"-"+lang);
}
Promise.all([...files].map(name => new Promise((ok, fail) => {
  const image = new Image();
  images[name] = image;
  image.onload = ok;
  image.onerror = () => fail(new Error("Missing preview asset · "+name));
  image.src = "previews/"+name+".png";
}))).then(init).catch(err => $("#status").textContent = err.message);
