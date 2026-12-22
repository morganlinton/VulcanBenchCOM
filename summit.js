// Approximate sunrise and sunset over Lake Tahoe using NOAA's solar equations.
// https://gml.noaa.gov/grad/solcalc/solareqns.PDF
// Work in UTC at the lake's longitude, independent of the visitor's time zone.
(function () {
  const {PI, sin, cos, acos, tan} = Math;
  const minute = 60000;
  const day = 1440 * minute;
  const degree = PI / 180;
  const latitude = 39.1 * degree;
  const longitude = -120.03;

  function sunlight(midnight) {
    const year = new Date(midnight).getUTCFullYear();
    const start = Date.UTC(year, 0, 1);
    const angle = 2 * PI * (midnight - start) / (Date.UTC(year + 1, 0, 1) - start);
    const correction = 229.18 * (0.000075 + 0.001868*cos(angle) - 0.032077*sin(angle)
      - 0.014615*cos(2*angle) - 0.040849*sin(2*angle));
    const declination = 0.006918 - 0.399912*cos(angle) + 0.070257*sin(angle)
      - 0.006758*cos(2*angle) + 0.000907*sin(2*angle)
      - 0.002697*cos(3*angle) + 0.00148*sin(3*angle);
    const noon = midnight + (720 - 4 * longitude - correction) * minute;
    const halfDay = 4 * minute / degree * acos(cos(90.833 * degree) / (cos(latitude) * cos(declination))
      - tan(latitude) * tan(declination));
    return {rise: Math.round(noon - halfDay), set: Math.round(noon + halfDay)};
  }

  const hero = document.querySelector(".hero");
  const light = hero.querySelector(".light-toggle");
  let overrideUntil = 0;
  try { overrideUntil = Number(sessionStorage.getItem("vb-light-until")); } catch {}
  let timer;
  function update(switchLight = false) {
    const now = Date.now();
    // Use the date at the lake, including when sunset falls on the next UTC date.
    const midnight = Math.floor((now + longitude * 4 * minute) / day) * day;
    const {rise, set} = sunlight(midnight);
    const dusk = now < rise || now >= set;
    const next = now < rise ? rise : now < set ? set : sunlight(midnight + day).rise;
    if (switchLight) {
      overrideUntil = overrideUntil === next ? 0 : next;
      try { sessionStorage.setItem("vb-light-until", String(overrideUntil)); } catch {}
    }
    const manual = overrideUntil === next;
    const dark = manual ? !dusk : dusk;
    hero.classList.toggle("dusk", dark);
    const label = dark ? "Daylight" : "Dusk";
    light.querySelector("span").textContent = label;
    light.title = manual ? "Return to Lake Tahoe " + label.toLowerCase()
      : "Switch to " + label.toLowerCase() + " until " + (dusk ? "sunrise" : "sunset") + " at Lake Tahoe";
    clearTimeout(timer);
    timer = setTimeout(update, next - now);
  }
  light.addEventListener("click", () => update(true));
  window.addEventListener("pageshow", () => update());
  document.addEventListener("visibilitychange", () => {
    if (!document.hidden) update();
  });
  update();
  light.hidden = false;
})();

// The inline route doubles as the static fallback. Measure the visible artwork
// directly so a separate SVG request or a hidden path cannot block playback.
(function () {
  "use strict";
  const art = document.querySelector(".landscape svg");
  const toggle = document.querySelector(".motion-toggle");
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const banner = art.querySelector("#banner");
  const emblem = art.querySelector("#emblem");
  if (!banner.getTotalLength || !banner.getPointAtLength) return;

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

  let visible = true, paused = reduced.matches, frame, previous, time = 0;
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
    toggle.classList.toggle("paused", paused);
    toggle.title = (paused ? "Play" : "Pause") + " flag and snow";
    toggle.setAttribute("aria-label", toggle.title);
    if (!visible || paused || document.hidden) return;
    previous = performance.now();
    frame = requestAnimationFrame(draw);
  }
  toggle.addEventListener("click", () => {
    paused = !paused;
    update();
  });
  reduced.addEventListener("change", () => {
    paused = reduced.matches;
    update();
  });
  document.addEventListener("visibilitychange", update);
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      update();
    }).observe(art);
  }
  flag(0);
  snow(0);
  update();
  toggle.hidden = false;
})();

// Keep a single summit visible for mouse, keyboard and touch users.
(function () {
  const map = document.querySelector(".peak-map");
  const peaks = map.querySelectorAll(".peak");
  function show(active) {
    for (const peak of peaks) {
      peak.setAttribute("aria-expanded", String(peak === active));
    }
  }
  for (const peak of peaks) {
    peak.addEventListener("pointerenter", event => {
      if (event.pointerType === "mouse") show(peak);
    });
    peak.addEventListener("pointerleave", event => {
      if (event.pointerType === "mouse") show(null);
    });
    peak.addEventListener("focus", () => {
      if (peak.matches(":focus-visible")) show(peak);
    });
    peak.addEventListener("blur", () => show(null));
    peak.addEventListener("click", () => {
      show(peak.getAttribute("aria-expanded") === "true" ? null : peak);
    });
  }
  document.addEventListener("pointerdown", event => {
    if (!map.contains(event.target)) show(null);
  });
  document.addEventListener("keydown", event => {
    if (event.key === "Escape") show(null);
  });
  show(null);
  map.hidden = false;
})();
