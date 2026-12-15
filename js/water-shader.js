/*!
 * water-shader.js - flowing "threads of light" background for the HSRW Submarine site.
 * Original implementation: domain-warped fractal noise, drawn as thin contour lines
 * (the threads) over a soft haze. No dependencies, no framework, one canvas.
 *
 * Usage:
 *   <canvas id="hero-water"></canvas>
 *   (load this file with a script tag, src="/js/water-shader.js")
 *   then: WaterShader.mount(document.getElementById('hero-water'));
 *
 * water.set({ speed: 0.3 })   change params live
 * water.destroy()             stop and free the GPU context
 */
(function (root) {
  'use strict';

  var DEFAULTS = {
    // four colours, ground (background) first, brightest last
    palette: ['#04070c', '#9cc8ff', '#3f6a9a', '#e8f4ff'],
    scale: 0.8,   // size of the folds
    warp: 1.1,    // how far the field folds over itself
    lines: 4,     // how many contour levels become threads
    speed: 0.6,   // drift speed, 0 holds still
    sharp: 30,    // higher = thinner threads
    haze: 0.6,    // soft glow between threads
    glow: 1.2,    // thread brightness
    fade: 0.6,    // darken toward the bottom so text stays readable
    grain: 0.3,   // film grain, hides gradient banding
    quality: 1,   // render scale, 1 = full, 0.5 = half resolution (cheaper on phones)
    fps: 0        // frame-rate cap, 0 = display rate (e.g. 30 on phones to save battery)
  };

  var VERT = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';

  var FRAG = [
    'precision highp float;',
    'uniform vec2 uRes;',
    'uniform float uTime;',
    'uniform vec3 uC0,uC1,uC2,uC3;',
    'uniform float uScale,uWarp,uLines,uSharp,uHaze,uGlow,uFade,uGrain;',

    'float hash(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}',

    // smooth value noise
    'float noise(vec2 p){',
    '  vec2 i=floor(p),f=fract(p);',
    '  f=f*f*(3.-2.*f);',
    '  return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);',
    '}',

    // fractal brownian motion, 4 octaves with a small rotation to avoid grid look
    'float fbm(vec2 p){',
    '  float v=0.,a=.5;',
    '  mat2 m=mat2(.8,-.6,.6,.8);',
    '  for(int i=0;i<4;i++){v+=a*noise(p);p=m*p*2.03+7.1;a*=.5;}',
    '  return v;',
    '}',

    'void main(){',
    '  vec2 uv=gl_FragCoord.xy/uRes;',
    '  float asp=uRes.x/uRes.y;',
    '  vec2 p=vec2((uv.x-.5)*asp,uv.y-.5)*(2.4*uScale)+3.0;',
    '  float t=uTime;',

    // two-stage domain warp: the field is bent by a field that is bent by another field
    '  vec2 q=vec2(fbm(p+vec2(0.,t*.35)),fbm(p+vec2(5.2,1.3)-vec2(t*.28,0.)));',
    '  vec2 r=vec2(fbm(p+uWarp*2.*q+vec2(1.7,9.2)+t*.15),fbm(p+uWarp*2.*q+vec2(8.3,2.8)-t*.12));',
    '  float f=fbm(p+uWarp*2.*r);',

    // threads = thin bands around every integer level of f*lines
    '  float s=abs(sin(f*uLines*3.14159));',
    '  float th=pow(1.-s,uSharp);',
    // core of the thread goes toward the brightest colour
    '  float core=pow(th,2.5);',

    // haze: soft body of the field, brightest where the field is high
    '  float body=smoothstep(.25,.85,f);',
    '  vec3 col=uC0;',
    '  col=mix(col,uC2,body*body*uHaze*.8);',
    '  col+=uC2*th*uGlow*.9;',
    '  col+=uC1*th*uGlow*.55*body;',
    '  col+=uC3*core*uGlow*.9;',

    // slow shimmer on the haze so still frames feel alive
    '  col+=uC1*uHaze*.06*fbm(p*3.+t*.2);',

    // fade toward the bottom (uv.y=0 is bottom in GL) for readable text
    '  float fd=smoothstep(.75,0.,uv.y);',
    '  col=mix(col,uC0,fd*uFade);',

    // film grain
    '  col+=(hash(gl_FragCoord.xy+fract(t)*91.7)-.5)*.05*uGrain;',
    '  gl_FragColor=vec4(col,1.);',
    '}'
  ].join('\n');

  function hexToRgb(h) {
    h = h.replace('#', '');
    if (h.length === 3) h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2];
    var n = parseInt(h, 16);
    return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
  }

  function compile(gl, type, src) {
    var s = gl.createShader(type);
    gl.shaderSource(s, src);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) {
      var log = gl.getShaderInfoLog(s);
      gl.deleteShader(s);
      throw new Error('Shader compile failed: ' + log);
    }
    return s;
  }

  function mount(canvas, options) {
    var opt = Object.assign({}, DEFAULTS, options || {});
    var gl = canvas.getContext('webgl', { antialias: false, alpha: false, powerPreference: 'low-power' });
    if (!gl) { canvas.classList.add('water-fallback'); return { set: function () {}, destroy: function () {} }; }

    var prog = gl.createProgram();
    try {
      gl.attachShader(prog, compile(gl, gl.VERTEX_SHADER, VERT));
      gl.attachShader(prog, compile(gl, gl.FRAGMENT_SHADER, FRAG));
    } catch (e) {
      console.error(e);
      canvas.classList.add('water-fallback');
      return { set: function () {}, destroy: function () {} };
    }
    gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) {
      console.error('Shader link failed: ' + gl.getProgramInfoLog(prog));
      canvas.classList.add('water-fallback');
      return { set: function () {}, destroy: function () {} };
    }
    gl.useProgram(prog);

    var buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); // one big triangle
    var loc = gl.getAttribLocation(prog, 'p');
    gl.enableVertexAttribArray(loc);
    gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);

    var U = {};
    ['uRes', 'uTime', 'uC0', 'uC1', 'uC2', 'uC3', 'uScale', 'uWarp', 'uLines', 'uSharp', 'uHaze', 'uGlow', 'uFade', 'uGrain']
      .forEach(function (n) { U[n] = gl.getUniformLocation(prog, n); });

    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var visible = true, hidden = document.hidden, raf = 0, destroyed = false;
    var simTime = 12.0;           // start from a nice-looking moment instead of t=0
    var last = 0;

    function applyParams() {
      var c = opt.palette.map(hexToRgb);
      gl.uniform3fv(U.uC0, c[0]); gl.uniform3fv(U.uC1, c[1]);
      gl.uniform3fv(U.uC2, c[2]); gl.uniform3fv(U.uC3, c[3]);
      gl.uniform1f(U.uScale, opt.scale); gl.uniform1f(U.uWarp, opt.warp);
      gl.uniform1f(U.uLines, opt.lines); gl.uniform1f(U.uSharp, opt.sharp);
      gl.uniform1f(U.uHaze, opt.haze);   gl.uniform1f(U.uGlow, opt.glow);
      gl.uniform1f(U.uFade, opt.fade);   gl.uniform1f(U.uGrain, opt.grain);
    }

    function resize() {
      var dpr = Math.min(window.devicePixelRatio || 1, opt.maxDpr || 2) * opt.quality; // sharp on retina phones
      var w = Math.max(2, Math.round(canvas.clientWidth * dpr));
      var h = Math.max(2, Math.round(canvas.clientHeight * dpr));
      if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
      gl.viewport(0, 0, w, h);
      gl.uniform2f(U.uRes, w, h);
    }

    function draw() {
      resize();
      gl.uniform1f(U.uTime, simTime);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    }

    function frame(now) {
      raf = 0;
      if (destroyed) return;
      if (opt.fps > 0 && last && now - last < 1000 / opt.fps - 2) { schedule(); return; } // frame-rate cap
      var dt = last ? Math.min((now - last) / 1000, 0.1) : 0;
      last = now;
      simTime += dt * opt.speed;
      draw();
      schedule();
    }

    function schedule() {
      if (raf || destroyed || reduce || !visible || hidden || opt.speed === 0) return;
      raf = requestAnimationFrame(frame);
    }

    // pause when scrolled away or tab hidden: saves battery on phones
    var io = ('IntersectionObserver' in window) ? new IntersectionObserver(function (e) {
      visible = e[0].isIntersecting; last = 0; schedule();
    }) : null;
    if (io) io.observe(canvas);
    function onVis() { hidden = document.hidden; last = 0; schedule(); }
    document.addEventListener('visibilitychange', onVis);
    window.addEventListener('resize', draw);

    applyParams();
    draw();       // always paint one frame (static image when motion is reduced)
    schedule();

    return {
      set: function (next) {
        Object.assign(opt, next);
        applyParams();
        if (!raf) { draw(); last = 0; } // while animating, the next frame picks the change up (keeps time flowing)
        schedule();
      },
      destroy: function () {
        destroyed = true;
        if (raf) cancelAnimationFrame(raf);
        if (io) io.disconnect();
        document.removeEventListener('visibilitychange', onVis);
        window.removeEventListener('resize', draw);
        var ext = gl.getExtension('WEBGL_lose_context');
        if (ext) ext.loseContext();
      }
    };
  }

  root.WaterShader = { mount: mount, defaults: DEFAULTS };
})(window);
