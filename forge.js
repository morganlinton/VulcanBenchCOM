/* VulcanBench: the steel V on the home page.
   Twelve bars, one per model that passed all 23 Frontier v4 tasks. Temper color climbs each bar from
   its tip as far as the lowest reasoning effort at which the model did it (Low is one step of five,
   Max is all five), so the resting picture is the chart. The pointer heats the metal: heat spreads
   along a bar, leaves an oxide film, and both fade.
   The colors are thin-film interference, which is what tints real tempered steel.
   Without WebGL 2, or before this loads, the still image in the page shows the same picture. */
(function () {
  "use strict";

  var DOMAIN = [-240, -330, 1380, 1140];         // the part of that space the heat is simulated in
  var SIM_W = 460, SIM_H = 380;

  var VERT = "#version 300 es\nin vec2 a;void main(){gl_Position=vec4(a,0.,1.);}";

  var COMMON = "#version 300 es\nprecision highp float;\n" +
    "const float R3=1.7320508;\n" +
    "struct Bar{float id;float edge;float across;float s;float len;float side;vec2 q;};\n" +
    // which bar a point is on: id 0..11, or -1 in a gap; edge = distance to the nearest edge
    "Bar bar(vec2 p){Bar b;b.side=step(450.,p.x);vec2 q=b.side>.5?vec2(900.-p.x,p.y):p;b.q=q;" +
    "float u=q.x-q.y/R3;float k=floor(u/69.);float f=u-k*69.;" +
    "b.edge=min(min(f,60.-f)*.866,450.-q.x);b.across=f/60.;b.s=(450.-q.x)*2.;b.len=(420.-k*69.)*2.;" +
    "b.id=(k<0.||k>5.||f>60.)?-1.:k+6.*b.side;return b;}\n";

  var SIM = COMMON +
    "uniform sampler2D uT;uniform vec4 uD;uniform vec2 uRes;uniform vec4 uTorch;uniform float uDt;uniform float uPower;out vec4 o;\n" +
    "float take(vec2 uv,float id,float c){vec2 p=uD.xy+uv*uD.zw;return bar(p).id==id?texture(uT,uv).r:c;}\n" +
    "void main(){vec2 uv=gl_FragCoord.xy/uRes;vec2 p=uD.xy+uv*uD.zw;Bar b=bar(p);vec4 c=texture(uT,uv);" +
    "if(b.id<0.){o=vec4(0.);return;}" +
    "vec2 e=1.6/uRes;float t=c.r;" +
    "float n=take(uv+vec2(e.x,0.),b.id,t)+take(uv-vec2(e.x,0.),b.id,t)+take(uv+vec2(0.,e.y),b.id,t)+take(uv-vec2(0.,e.y),b.id,t);" +
    "t=mix(t,n*.25,.82);" +
    // the torch follows a segment, so a fast pointer leaves a line and not dots
    "vec2 ab=uTorch.zw-uTorch.xy;float h=clamp(dot(p-uTorch.xy,ab)/max(dot(ab,ab),1e-3),0.,1.);float d=length(p-uTorch.xy-ab*h);" +
    "t+=uPower*uDt*exp(-d*d/1500.);t*=exp(-uDt*.62);t=min(t,1.25);" +
    "float film=max(c.g*exp(-uDt*.085),smoothstep(.08,.95,t));" +
    "o=vec4(t,film,0.,1.);}";

  var DRAW = COMMON +
    "uniform sampler2D uT;uniform vec4 uD;uniform vec2 uRes;uniform vec2 uOrigin;uniform float uScale;uniform float uShare[12];uniform float uRise;uniform vec2 uLight;uniform float uSeed;uniform float uSharp;out vec4 o;\n" +
    "float hash(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}\n" +
    "float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}\n" +
    "float fbm(vec2 p){return .5*noise(p)+.27*noise(p*2.1+7.)+.15*noise(p*4.3+3.);}\n" +
    // light reflected off steel through an oxide film of optical thickness nd, in nanometres
    "vec3 film(float nd){vec3 l=vec3(655.,545.,452.);vec3 ph=12.566*nd/l;float a=smoothstep(0.,70.,nd);vec3 c=1.-.9*a*(.5-.5*cos(ph));c*=mix(1.,.62/max(dot(c,vec3(.3,.5,.2)),.3),.35*a);float g=dot(c,vec3(.3,.5,.2));return max(mix(vec3(g),c,1.25),0.);}\n" +
    "float box(float x,float c,float w,float s){return smoothstep(c-w-s,c-w,x)-smoothstep(c+w,c+w+s,x);}\n" +
    // the room the steel reflects: one long window, one low strip, a dim sky
    "float room(vec2 r){float v=.075+.05*smoothstep(-.6,.8,-r.y);" +
    "v+=1.15*box(r.x+r.y*.32,uLight.x,.045,.16);v+=.42*box(r.x-r.y*.5,uLight.x-.62,.03,.2);v+=.42*box(r.x-r.y*.2,uLight.x+.58,.03,.18);v+=.30*box(r.y,uLight.y,.03,.14);return v;}\n" +
    "void main(){vec2 px=vec2(gl_FragCoord.x,uRes.y-gl_FragCoord.y);vec2 p=uOrigin+px*uScale;Bar b=bar(p);float aa=uScale*1.1;vec3 col=vec3(0.);" +
    "vec2 along=normalize(vec2(1.,R3));vec2 perp=vec2(along.y,-along.x);" +
    "vec4 sim=texture(uT,(p-uD.xy)/uD.zw);" +
    "if(b.id>=0.){" +
    "float k=mod(b.id,6.);float id=b.id+uSeed;" +
    "float l=dot(b.q,along),w=dot(b.q,perp);" +
    // hammer marks, then the grain left by polishing along the bar
    "vec2 hp=vec2(l*.0065,w*.019)+id*17.3;float e=.35;float h0=fbm(hp),hx=fbm(hp+vec2(e,0.)),hy=fbm(hp+vec2(0.,e));" +
    "vec2 ham=vec2(hx-h0,hy-h0)*.085;" +
    "float fine=clamp(1.5-uScale*uSharp,0.,1.);float gr=.8*(noise(vec2(l*.0045,w*.55)+id*31.)-.5);gr+=.55*(noise(vec2(l*.009,w*1.25)+id*11.)-.5)+.5*fine*(noise(vec2(l*.02,w*2.7)+id*7.)-.5);" +
    "float slope=0.;float ed=b.across<.5?-1.:1.;float side=min(b.across,1.-b.across)*52.;" +
    "slope=ed*(1.-smoothstep(0.,6.5,side))*.95;" +
    "float mit=(1.-smoothstep(0.,6.,450.-b.q.x));" +
    "vec2 t2=perp*(slope+gr*.13+ham.y+(hash(vec2(id,3.))-.5)*.20)+along*(ham.x*.8+(hash(vec2(id,9.))-.5)*.16)+vec2(mit*.7,0.);" +
    "if(b.side>.5)t2.x=-t2.x;" +
    "vec2 view=(p-vec2(450.,330.))/900.;" +
    "vec2 r=t2*1.25+view*vec2(1.05,.72);" +
    "float lit=room(r);float fres=.72+.5*pow(clamp(length(t2),0.,1.),2.);" +
    "float share=uShare[int(b.id)]*uRise;float fr=(225.+(420.-k*69.)*1.5-l)/b.len;" +
    "float wob=(fbm(vec2(l*.016,w*.05)+id*5.)-.46)*.10*smoothstep(0.,.05,share);" +
    "float up=share>0.?clamp(1.-(fr+wob*share*2.)/share,0.,1.):0.;" +
    "float nd=max(208.*pow(up,.64),212.*sim.g);" +
    "vec3 tint=film(nd);float body=smoothstep(8.,90.,nd);" +
    "vec3 steel=vec3(.90,.955,1.);" +
    "col=steel*lit*fres*mix(vec3(1.),tint*1.12,body);" +
    "col+=pow(tint,vec3(1.35))*body*(.17+.17*h0);" +
    "col*=.80+.45*h0;" +
    // above a dull red the metal gives off its own light
    "float hot=smoothstep(.52,1.2,sim.r);col+=vec3(1.7,.36,.06)*hot*hot*1.25+vec3(.9,.7,.4)*pow(hot,5.);" +
    "col*=smoothstep(0.,aa+.4,b.edge);" +
    "col*=mix(.40,1.,smoothstep(-80.,240.,p.y));" +
    "}" +
    "col=col/(1.+col*.42);col=pow(col,vec3(.86));" +
    "vec3 bg=vec3(.0275,.0305,.036);col=max(col,bg);col+=(hash(px+uSeed)-.5)*.011;o=vec4(col,1.);}";

  function program(gl, frag) {
    var p = gl.createProgram();
    [[gl.VERTEX_SHADER, VERT], [gl.FRAGMENT_SHADER, frag]].forEach(function (s) {
      var sh = gl.createShader(s[0]);
      gl.shaderSource(sh, s[1]); gl.compileShader(sh);
      if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(sh));
      gl.attachShader(p, sh);
    });
    gl.bindAttribLocation(p, 0, "a");
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    var u = {};
    for (var i = 0, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i < n; i++) {
      var name = gl.getActiveUniform(p, i).name.replace("[0]", "");
      u[name] = gl.getUniformLocation(p, name);
    }
    return { p: p, u: u };
  }

  // options: shares (12 numbers), frame(width, height) -> {x, y, scale} placing the V, still (draw once)
  function Forge(canvas, options) {
    var gl = canvas.getContext("webgl2", { antialias: false, alpha: false, powerPreference: "high-performance", preserveDrawingBuffer: !!options.still });
    if (!gl || !gl.getExtension("EXT_color_buffer_float") && !gl.getExtension("EXT_color_buffer_half_float")) return null;
    var sim = program(gl, SIM), draw = program(gl, DRAW);
    var quad = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, quad);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);

    var tex = [0, 1].map(function () {
      var t = gl.createTexture(), f = gl.createFramebuffer();
      gl.bindTexture(gl.TEXTURE_2D, t);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, SIM_W, SIM_H, 0, gl.RGBA, gl.HALF_FLOAT, null);
      [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]].forEach(function (p) { gl.texParameteri(gl.TEXTURE_2D, p[0], p[1]); });
      gl.bindFramebuffer(gl.FRAMEBUFFER, f);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
      return { t: t, f: f };
    });
    if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) return null;

    var state = { rise: options.still ? 1 : 0, light: [0.03, 0.28], torch: null, last: null, warm: 0, view: { x: 0, y: 0, scale: 1 } };

    function size() {
      var ratio = options.ratio || Math.min(window.devicePixelRatio || 1, 1.75);
      var w = canvas.clientWidth, h = canvas.clientHeight;
      while (w * h * ratio * ratio > 3.6e6) ratio *= 0.92;   // keep large screens smooth
      canvas.width = Math.round(w * ratio); canvas.height = Math.round(h * ratio);
      state.view = options.frame(w, h); state.ratio = ratio;
    }

    function heat(dt) {
      var a = state.last || state.torch, b = state.torch;
      gl.useProgram(sim.p);
      gl.viewport(0, 0, SIM_W, SIM_H);
      gl.bindFramebuffer(gl.FRAMEBUFFER, tex[1].f);
      gl.bindTexture(gl.TEXTURE_2D, tex[0].t);
      gl.uniform4fv(sim.u.uD, DOMAIN);
      gl.uniform2f(sim.u.uRes, SIM_W, SIM_H);
      gl.uniform4f(sim.u.uTorch, a ? a[0] : -9999, a ? a[1] : -9999, b ? b[0] : -9999, b ? b[1] : -9999);
      gl.uniform1f(sim.u.uDt, dt);
      gl.uniform1f(sim.u.uPower, b ? 4.6 : 0);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      tex.reverse();
      state.last = b;
    }

    function paint() {
      var v = state.view;
      gl.useProgram(draw.p);
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      gl.viewport(0, 0, canvas.width, canvas.height);
      gl.bindTexture(gl.TEXTURE_2D, tex[0].t);
      gl.uniform4fv(draw.u.uD, DOMAIN);
      gl.uniform2f(draw.u.uRes, canvas.width, canvas.height);
      gl.uniform2f(draw.u.uOrigin, v.x, v.y);
      gl.uniform1f(draw.u.uScale, v.scale / state.ratio);
      gl.uniform1fv(draw.u.uShare, options.shares);
      gl.uniform1f(draw.u.uRise, state.rise);
      gl.uniform2fv(draw.u.uLight, state.light);
      gl.uniform1f(draw.u.uSeed, options.seed || 0);
      gl.uniform1f(draw.u.uSharp, 1.1);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    }

    size();
    return { state: state, size: size, heat: heat, paint: paint, gl: gl };
  }

  window.VulcanForge = Forge;

  /* ---- the live one on the home page ---- */
  var host = document.querySelector("[data-forge]");
  if (!host) return;
  var canvas = document.createElement("canvas");
  canvas.setAttribute("aria-hidden", "true");
  host.appendChild(canvas);
  var calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  var still = host.querySelector("img");
  function place() {
    // the still image holds the V's place on the page; it shows the V's space from (-100, -160), 1100 units wide
    var h = host.getBoundingClientRect(), r = still.getBoundingClientRect(), scale = 1100 / r.width;
    return { x: -100 - (r.left - h.left) * scale, y: -160 - (r.top - h.top) * scale, scale: scale };
  }

  var forge;
  try { forge = Forge(canvas, { shares: host.dataset.forge.split(",").map(Number), frame: place }); } catch (e) { forge = null; }
  if (!forge) { canvas.remove(); return; }
  host.classList.add("live");

  var st = forge.state, running = false, before = 0, born = 0, seen = true, idle = 0, aim = [0.03, 0.28];

  function frame(now) {
    if (!seen) { running = false; return; }
    var dt = Math.min((now - before) / 1000, 1 / 24) || 1 / 60;
    before = now; born = born || now;
    var age = (now - born) / 1000;
    st.rise = calm ? 1 : 1 - Math.pow(1 - Math.min(age / 3.4, 1), 3);
    var sweep = calm ? 0 : Math.pow(1 - Math.min(age / 2.8, 1), 3) * -1.1;
    st.light[0] += (aim[0] - st.light[0]) * Math.min(dt * 5, 1);
    st.light[1] += (aim[1] - st.light[1]) * Math.min(dt * 5, 1);
    var real = st.light[0]; st.light[0] = real + sweep;
    forge.heat(dt); forge.paint();
    st.light[0] = real;
    // heat and film fade in under a minute; after that the picture is still, so stop drawing it
    idle = st.torch ? 0 : idle + dt;
    if (idle > 45 && age > 4 || calm) { running = false; return; }
    requestAnimationFrame(frame);
  }
  function wake() { idle = 0; if (!running && seen) { running = true; before = performance.now(); requestAnimationFrame(frame); } }

  function point(e) {
    if (calm || e.pointerType === "touch" && e.type === "pointermove" && !st.torch) return;
    var r = canvas.getBoundingClientRect(), v = st.view;
    var x = e.clientX - r.left, y = e.clientY - r.top;
    st.torch = y < r.height && y > 0 ? [v.x + x * v.scale, v.y + y * v.scale] : null;
    aim[0] = (x / r.width - 0.5) * 0.7; aim[1] = 0.28 + (y / r.height - 0.5) * 0.3;
    wake();
  }
  var hero = host.closest("section") || host;
  hero.addEventListener("pointermove", point, { passive: true });
  hero.addEventListener("pointerdown", point, { passive: true });
  ["pointerleave", "pointerup", "pointercancel"].forEach(function (n) {
    hero.addEventListener(n, function (e) { if (n === "pointerleave" || e.pointerType === "touch") { st.torch = null; st.last = null; } }, { passive: true });
  });
  // scrolling moves the light across the metal
  window.addEventListener("scroll", function () { if (!calm && seen) { aim[0] = Math.sin(window.scrollY / 260) * 0.35; wake(); } }, { passive: true });
  new IntersectionObserver(function (en) { seen = en[0].isIntersecting; if (seen) wake(); }).observe(host);
  new ResizeObserver(function () { forge.size(); wake(); if (calm) forge.paint(); }).observe(canvas);
  canvas.addEventListener("webglcontextlost", function () { seen = false; host.classList.remove("live"); canvas.remove(); });
  wake();
})();
