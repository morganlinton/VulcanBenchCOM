// Daylight is the default. Dusk is local to the summit in this tab.
(function () {
  const hero = document.querySelector(".hero");
  const light = hero.querySelector(".light-toggle");
  function setDusk(enabled) {
    hero.classList.toggle("dusk", enabled);
    const label = enabled ? "Daylight" : "Dusk";
    light.querySelector("span").textContent = label;
    light.title = "Switch to " + label.toLowerCase();
  }
  light.addEventListener("click", () => {
    const enabled = !hero.classList.contains("dusk");
    setDusk(enabled);
    try { sessionStorage.setItem("vb-dusk", String(enabled)); } catch {}
  });
  let dusk = false;
  try { dusk = sessionStorage.getItem("vb-dusk") === "true"; } catch {}
  setDusk(dusk);
  light.hidden = false;
})();

// The static route artwork stays in place until the animated version is ready.
(async function () {
  "use strict";
  const scene = document.querySelector(".landscape");
  const toggle = document.querySelector(".motion-toggle");
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  if (!scene || !toggle || !("IntersectionObserver" in window)) return;

  const response = await fetch("assets/art/route.svg");
  if (!response.ok) return;
  const art = new DOMParser().parseFromString(await response.text(), "image/svg+xml").documentElement;
  const banner = art.querySelector("#banner");
  const emblem = art.querySelector("#emblem");
  if (!banner || !emblem) return;
  art.setAttribute("focusable", "false");
  art.style.display = "none";
  scene.append(art);

  // Sample the two original logo paths once. Use the same cloth coordinates
  // for the printed mark, both hems and the notched fly edge.
  const mark = Array.from(emblem.querySelectorAll("path"), path => {
    const length = path.getTotalLength();
    const points = [];
    for (let i = 0; i < length; i += 0.8) {
      const p = path.getPointAtLength(i);
      points.push([(26 + 1.45 * p.x) / 211, (1.45 * (p.y - 24) + 29) / 131]);
    }
    return {path, points};
  });
  emblem.removeAttribute("transform");
  const outline = [];
  for (let i = 0; i <= 48; i++) outline.push([i/48, 0]);
  outline.push([193/211, 0.5]);
  for (let i = 48; i >= 0; i--) outline.push([i/48, 1]);

  const gradient = art.querySelector("#cloth");
  gradient.replaceChildren();
  const stops = Array.from({length: 17}, (_, i) => {
    const stop = document.createElementNS(art.namespaceURI, "stop");
    stop.setAttribute("offset", i/16);
    gradient.append(stop);
    return stop;
  });

  function flag(time) {
    const phase = 3.4*time + 0.5*Math.sin(1.4*time);
    const gust = 0.87 + 0.13*Math.sin(1.7*time);
    function project([u, v]) {
      const wave = 7.2*u - phase + 0.24*v;
      const ripple = 15*u - 1.65*phase;
      const x = 1205 + 211*u + u*(4*Math.cos(wave) - 4 + 2*Math.sin(ripple));
      const y = 71 + 131*v + 6*u + gust*(17*u*Math.sin(wave) + 5*u*u*Math.sin(ripple));
      return x.toFixed(2) + "," + y.toFixed(2);
    }
    banner.setAttribute("d", "M" + outline.map(project).join(" ") + "Z");
    mark.forEach(({path, points}) => path.setAttribute("d", "M" + points.map(project).join(" ") + "Z"));
    stops.forEach((stop, i) => {
      const tone = Math.round(33 + 19*Math.cos(7.2*i/16 - phase) + 5*Math.sin(15*i/16 - 1.65*phase));
      stop.setAttribute("stop-color", "rgb(" + tone + "," + tone + "," + (tone-1) + ")");
    });
  }

  // Flakes nearer the viewer fall faster and travel farther with each gust.
  const snowLayer = document.createElementNS(art.namespaceURI, "g");
  snowLayer.setAttribute("id", "snow");
  art.insertBefore(snowLayer, banner);
  const flakes = Array.from({length: 108}, () => {
    const dot = document.createElementNS(art.namespaceURI, "circle");
    const depth = Math.random();
    dot.setAttribute("r", 1.6 + 3.9*depth);
    dot.setAttribute("opacity", 0.35 + depth*0.54);
    snowLayer.append(dot);
    return {dot, x: Math.random()*1340, y: Math.random()*920, speed: 33+depth*56};
  });
  function snow(t) {
    for (const f of flakes) {
      const drift = f.speed*(0.34*t + 0.10*Math.sin(t*1.7) + 0.17*Math.sin(t+f.x));
      const x = 450 + (f.x + drift) % 1340;
      const y = (f.y + f.speed*t) % 920 - 10;
      const light = Math.min(1, Math.max(0, (y - 310)/240));
      f.dot.setAttribute("fill", "rgb(" + (168+87*light) + "," + (187+68*light) + "," + (203+52*light) + ")");
      f.dot.setAttribute("transform", "translate(" + x.toFixed(1) + " " + y.toFixed(1) + ")");
    }
  }

  let visible = false, paused = false, frame, previous, time = 0;
  function draw(now) {
    if (now - previous >= 32) {
      time += Math.min(now-previous, 75)/1000;
      previous = now;
      flag(time);
      snow(time);
    }
    frame = requestAnimationFrame(draw);
  }
  function update() {
    cancelAnimationFrame(frame);
    const enabled = !reduced.matches;
    toggle.hidden = !enabled;
    scene.classList.toggle("moving", enabled);
    art.style.display = enabled ? "block" : "none";
    if (!enabled || !visible || paused || document.hidden) return;
    previous = performance.now();
    frame = requestAnimationFrame(draw);
  }
  toggle.addEventListener("click", () => {
    paused = !paused;
    toggle.classList.toggle("paused", paused);
    toggle.setAttribute("aria-label", (paused ? "Play" : "Pause") + " flag and snow");
    update();
  });
  flag(0);
  snow(0);
  reduced.addEventListener("change", update);
  document.addEventListener("visibilitychange", update);
  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    update();
  }).observe(scene);
})().catch(() => {
  // The original artwork is the fallback for browsers without SVG geometry support.
  document.querySelector(".landscape")?.classList.remove("moving");
});
