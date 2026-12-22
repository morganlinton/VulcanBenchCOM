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
  const clock = document.querySelector(".tahoe-clock");
  const format = new Intl.DateTimeFormat("en-US", {
    timeZone: "America/Los_Angeles", hour: "numeric", minute: "2-digit",
  });
  let overrideUntil = 0;
  if (!clock) {
    try { overrideUntil = Number(sessionStorage.getItem("vb-light-until")); } catch {}
  }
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
      if (!clock) {
        try { sessionStorage.setItem("vb-light-until", String(overrideUntil)); } catch {}
      }
    }
    const manual = overrideUntil === next;
    const dark = manual ? !dusk : dusk;
    hero.classList.toggle("dusk", dark);
    const label = dark ? "Daylight" : "Dusk";
    light.querySelector("span").textContent = label;
    light.title = manual ? "Return to Lake Tahoe " + label.toLowerCase()
      : "Switch to " + label.toLowerCase() + " until " + (dusk ? "sunrise" : "sunset") + " at Lake Tahoe";
    if (clock) {
      clock.textContent = format.format(now) + " PT";
      document.querySelector("#sunrise").textContent = format.format(rise);
      document.querySelector("#sunset").textContent = format.format(set);
      hero.classList.toggle("manual-light", manual);
    }
    clearTimeout(timer);
    timer = setTimeout(update, clock ? Math.min(next - now, minute - now % minute) : next - now);
  }
  document.querySelector("#restore")?.addEventListener("click", () => {
    overrideUntil = 0;
    update();
  });
  document.querySelector("#blizzard")?.addEventListener("click", event => {
    const clear = event.currentTarget.hasAttribute("data-storm");
    if (hero.classList.contains("dusk") === clear) update(true);
  });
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

  // The terrain faces 63 degrees west of north. Turn NOAA's source bearing
  // downwind, then measure it clockwise from the camera's line of sight.
  const viewBearing = 297;
  const compass = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
    "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"];
  let yaw = Math.PI/2, targetYaw = yaw;
  function faceDownwind(from) {
    const angle = (from + 180 - viewBearing) * Math.PI/180;
    const across = Math.sin(angle);
    // Leave some fabric in view even for winds nearly along the sightline.
    const side = across < 0 ? -1 : 1;
    return Math.atan2(across + 0.85*side, Math.cos(angle));
  }

  // Ease into new observations. Integrating the phase keeps the fabric moving
  // continuously as the wind picks up or drops, even on a long-open page.
  const fallbackBreeze = 7;
  let speed = fallbackBreeze, phase = 0;
  function flag(t, dt, still = false) {
    const steady = report?.windKnots ?? fallbackBreeze;
    const peak = report?.gustKnots ?? steady;
    // METAR gives the peak gust, not its timing. Space out brief surges.
    const surge = Math.max(0, 0.7*Math.sin(1.3*t) + 0.3*Math.sin(0.57*t + 1)) ** 2;
    const target = Math.min(50, steady + (peak - steady)*surge);
    if (still) {
      speed = target;
      yaw = targetYaw;
    } else if (speed === 0 && target === 0) return;
    speed += (target - speed) * (1 - Math.exp(-3*dt));
    if (speed < 0.01) speed = 0;
    // Take the shorter turn around the pole, including across north.
    const delta = targetYaw - yaw;
    const turn = Math.atan2(Math.sin(delta), Math.cos(delta));
    yaw += Math.max(-4*dt, Math.min(4*dt, turn * (1 - Math.exp(-6*dt))));
    const span = Math.sin(yaw);
    const depth = Math.cos(yaw);
    const lift = 1 - Math.exp(-speed/6);
    phase += dt * (2*lift + 0.23*speed) * (1 + 0.14*Math.sin(1.4*t));
    const slack = 1 - lift;
    const flutter = lift * (1 + 0.12*Math.sin(1.7*t));
    function project([u, v], logo) {
      // Print the mark upright on both faces, centered at x = 98.5.
      if (logo && span < 0) u = 197/211 - u;
      const wave = 7.2*u - phase + 0.24*v;
      const ripple = 15*u - 1.65*phase;
      // The loose end sags and tucks under more than the cloth near the pole.
      const reach = 211*u - slack*u*u*(56 + 22*v)
        + u*(4*Math.cos(wave) - 4 + 2*Math.sin(ripple));
      const x = 1205 + span*reach;
      const y = 71 + 131*v - depth*u*lift*(30 + 24*v)
        + slack*u*(0.35 + 0.65*u)*(71 - 12*v)
        + u*((4 + 16*flutter)*Math.sin(wave) + 7*u*flutter*Math.sin(ripple));
      return x.toFixed(2) + "," + y.toFixed(2);
    }
    banner.setAttribute("d", "M" + outline.map(p => project(p, false)).join(" ") + "Z");
    mark.forEach(({path, points}) => path.setAttribute("d", "M" + points.map(p => project(p, true)).join(" ") + "Z"));
    gradient.setAttribute("x1", span < 0 ? "1" : "0");
    gradient.setAttribute("x2", span < 0 ? "0" : "1");
    stops.forEach((stop, i) => {
      const tone = Math.round(33 + 19*Math.cos(7.2*i/16 - phase) + 5*Math.sin(15*i/16 - 1.65*phase));
      stop.setAttribute("stop-color", "rgb(" + tone + "," + tone + "," + (tone-1) + ")");
    });
  }

  // Snow intensity and wind speed come from the same observation.
  const snowLayer = document.createElementNS(art.namespaceURI, "g");
  snowLayer.setAttribute("id", "snow");
  art.insertBefore(snowLayer, banner);
  const flakes = [];
  const levels = ["No snow reported", "Light snow", "Moderate snow", "Heavy snow"];
  const stations = {KTVL: "South Lake Tahoe", KTRK: "Truckee Tahoe"};
  const desk = document.querySelector(".weather-desk");
  const mode = document.querySelector("#weather-mode");
  const observation = document.querySelector("#observation");
  const mphPerKnot = 1.15078;
  const toMph = knots => Math.round(knots * mphPerKnot);
  let live, simulation, report, level = 0, nextCheck = 0, timer, fetching = false;
  let liveYaw = yaw;

  // Keep receiving fresh station reports during a simulation. Only the
  // displayed scene changes, so returning to live needs no extra request.
  function receive(current) {
    live = current;
    if (Number.isFinite(live?.windFromDegrees)) liveYaw = faceDownwind(live.windFromDegrees);
    if (!simulation) setWeather(current);
  }

  function setWeather(current) {
    report = current;
    targetYaw = simulation ? faceDownwind(simulation.windFromDegrees) : liveYaw;
    level = report?.level ?? 0;
    const count = [0, 85, 220, 520][level];
    while (flakes.length > count) flakes.pop().dot.remove();
    while (flakes.length < count) {
      const dot = document.createElementNS(art.namespaceURI, "circle");
      const depth = Math.random();
      dot.setAttribute("r", 1.6 + 3.9*depth);
      dot.setAttribute("opacity", 0.35 + depth*0.54);
      snowLayer.append(dot);
      flakes.push({dot, x: Math.random()*1340, y: Math.random()*920, speed: 33+depth*56});
    }
    if (desk) {
      syncControls();
      if (paused) flag(time, 0, true);
    }
    snow(time, 0);
    describeMotion();
  }

  function describeMotion() {
    const action = (paused ? "Play" : "Pause") + " flag and snow";
    toggle.setAttribute("aria-label", action);
    toggle.title = action;
    toggle.removeAttribute("aria-description");
    if (mode) {
      mode.dataset.state = simulation ? "custom" : report ? "live" : "offline";
      mode.textContent = simulation ? "Simulation" : report ? "Live weather"
        : live === undefined ? "Checking Tahoe weather" : "Weather unavailable";
      observation.textContent = live === null ? "Showing a gentle breeze until a fresh report arrives." : "";
    }
    if (report) {
      const localTime = !simulation && new Date(report.observed).toLocaleTimeString("en-US", {
        timeZone: "America/Los_Angeles", hour: "numeric", minute: "2-digit", timeZoneName: "short",
      });
      const mph = knots => toMph(knots) + " mph";
      let wind = report.windKnots == null ? "Wind unavailable" : "Wind " + mph(report.windKnots);
      const from = report.windFromDegrees;
      if (report.windKnots > 0 && Number.isFinite(from)) {
        const sector = Math.round(from / 22.5);
        wind += " from " + compass[sector % 16] + " (" + from + "°) toward " + compass[(sector + 8) % 16];
      } else if (report.variableWind) {
        wind += ", variable direction";
      }
      if (report.gustKnots) wind += ", gusts to " + mph(report.gustKnots);
      const source = simulation ? "Simulated weather" : stations[report.station] + " · " + localTime + " (NOAA)";
      const conditions = (simulation && !level ? "Snow off" : levels[level]) + " · " + wind;
      const details = conditions + "\n" + source;
      if (observation) {
        const gust = report.gustKnots ? " · Gusts to " + mph(report.gustKnots) : "";
        observation.textContent = !desk ? details : simulation ? conditions : source + gust;
      }
      toggle.title += "\n" + details;
      toggle.setAttribute("aria-description", details);
    }
  }

  async function checkWeather() {
    clearTimeout(timer);
    if (fetching || !visible || document.hidden) return;
    if (live && live.expires <= Date.now()) receive(null);
    if (Date.now() >= nextCheck) {
      fetching = true;
      try {
        const response = await fetch("/api/tahoe-snow", {signal: AbortSignal.timeout(15000)});
        const data = response.ok && await response.json();
        if (data && stations[data.station] && Number.isInteger(data.level) && levels[data.level]
            && Number.isFinite(data.observed) && data.expires > Date.now()) {
          receive(data);
        }
      } catch {
        // Retain the last observation only while it is fresh.
      } finally {
        if (live === undefined) receive(null);
        fetching = false;
        // Match the shorter cache lifetime when there is no usable report.
        nextCheck = Date.now() + (live ? 5 : 1) * 60 * 1000;
      }
    }
    if (visible && !document.hidden) {
      const wake = Math.min(nextCheck, live?.expires ?? Infinity);
      timer = setTimeout(checkWeather, Math.max(0, wake - Date.now()));
    }
  }

  const wind = desk?.querySelector("#speed");
  const bearing = desk?.querySelector("#bearing");
  const blizzard = document.querySelector("#blizzard");
  function syncControls() {
    desk.querySelector('input[name="snow"][value="' + level + '"]').checked = true;
    const mph = toMph(report?.windKnots ?? fallbackBreeze);
    wind.max = Math.max(55, mph);
    wind.value = mph;
    if (report?.windFromDegrees != null) bearing.value = report.windFromDegrees;
    const from = report?.windFromDegrees;
    const storm = simulation && level === 3 && mph === 42 && from === 235;
    blizzard.toggleAttribute("data-storm", Boolean(storm));
    blizzard.querySelector("span").textContent = storm ? "Clear the sky" : "Try a blizzard";
    const direction = from != null ? compass[Math.round(from/22.5) % 16] + " · " + from + "°"
      : report?.variableWind ? "Variable" : mph === 0 ? "Calm" : "Unknown";
    const speedLabel = report?.windKnots == null ? "Unknown" : mph + " mph";
    desk.querySelector("#speed-value").textContent = speedLabel;
    desk.querySelector("#bearing-value").textContent = direction;
    wind.setAttribute("aria-valuetext", speedLabel);
    bearing.setAttribute("aria-valuetext", direction);
    desk.querySelector("#needle").style.transform = "rotate(" + bearing.value + "deg)";
    desk.querySelector("#needle").style.opacity = from == null ? 0.2 : 1;
    for (const range of [wind, bearing]) range.style.setProperty("--fill", range.value / range.max * 100 + "%");
  }

  if (desk) {
    const hero = document.querySelector(".hero");
    function preview() {
      simulation = {
        level: Number(desk.querySelector("input:checked").value),
        windKnots: wind.valueAsNumber / mphPerKnot,
        windFromDegrees: bearing.valueAsNumber,
      };
      hero.classList.add("custom-weather");
      setWeather(simulation);
    }
    desk.addEventListener("input", preview);
    blizzard.addEventListener("click", () => {
      const clear = blizzard.hasAttribute("data-storm");
      wind.value = clear ? 0 : 42;
      bearing.value = 235;
      desk.querySelector(clear ? 'input[value="0"]' : 'input[value="3"]').checked = true;
      preview();
    });
    document.querySelector("#restore").addEventListener("click", () => {
      simulation = null;
      hero.classList.remove("custom-weather");
      setWeather(live);
      checkWeather();
    });
    syncControls();
    desk.hidden = false;
    hero.querySelector(".cta").hidden = false;
  }

  function snow(t, dt) {
    const gust = Math.sin(yaw) * Math.min(1, speed/7) * (0.12 + level*0.20 + 0.19*Math.sin(t*1.7));
    for (const f of flakes) {
      const fall = dt*f.speed*(0.64 + level*0.36);
      f.x = (1340 + f.x + fall*(gust + 0.16*Math.sin(t+f.speed))) % 1340;
      f.y = (f.y + fall) % 920;
      const light = Math.min(1, Math.max(0, (f.y - 320)/240));
      f.dot.setAttribute("fill", "rgb(" + (168+87*light) + "," + (187+68*light) + "," + (203+52*light) + ")");
      f.dot.setAttribute("transform", "translate(" + (450+f.x).toFixed(1) + " " + (f.y-10).toFixed(1) + ")");
    }
  }

  let visible = true, paused = reduced.matches, frame, previous, time = 0;
  function draw(now) {
    if (now - previous >= 32) {
      const dt = Math.min(now-previous, 75)/1000;
      time += dt;
      previous = now;
      flag(time, dt);
      snow(time, dt);
    }
    frame = requestAnimationFrame(draw);
  }
  function update() {
    cancelAnimationFrame(frame);
    toggle.classList.toggle("paused", paused);
    describeMotion();
    checkWeather();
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
  flag(0, 0);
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

// The info link goes directly to the guide when dialogs are unavailable.
(function () {
  const panel = document.querySelector(".tahoe-panel");
  if (!panel?.showModal) return;
  const link = document.querySelector(".summit-info");
  link.setAttribute("aria-haspopup", "dialog");
  link.addEventListener("click", event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    panel.showModal();
  });
  panel.addEventListener("click", event => {
    if (event.target === panel) panel.close();
  });
})();
