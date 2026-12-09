/*!
 * bg-shader.js - soft animated shader backgrounds for the HSRW Submarine pages.
 * Original code, no dependencies. Four looks, one canvas:
 *   'pools'  : slow glowing pools of colour drifting about, with a faint dot grid
 *   'fluted' : the same glow seen through vertical ribbed glass
 *   'grain'  : big soft gradients with heavy film grain
 *   'dither' : the glow rendered as chunky ordered-dither pixels
 *   'prism'  : a glowing tilted sheet of light that splits into colours, like light through a prism
 *
 * <canvas id="bg" aria-hidden="true"></canvas>
 * BgShader.mount(document.getElementById('bg'), { mode: 'pools' });
 *
 * handle.set({ speed: 0.2 })  change settings live
 * handle.destroy()            stop and release the GPU context
 */
(function (root) {
  'use strict';

  var MODES = { pools: 0, fluted: 1, grain: 2, dither: 3, prism: 4 };

  var DEFAULTS = {
    mode: 'pools',
    palette: ['#000000', '#338ced', '#e76624', '#00a888'], // ground, then three glow colours
    speed: 0.5,     // 0 holds still
    size: 5.5,      // pool size, bigger number = smaller pools
    warp: 0.35,     // how wobbly the pools are
    bright: 0.34,   // glow strength
    grain: 0.12,    // film grain
    ribs: 16,       // fluted: number of glass ribs across the screen
    px: 3,          // dither: pixel size in screen pixels
    quality: 1,     // render scale, lower is cheaper
    fps: 0,         // 0 = every frame, 30 = capped (good for phones)
    tilt: 0.32,     // prism: slope of the sheet
    spread: 3.56,   // prism: sheet thickness, small = thicker
    bands: 3.2,     // prism: how often the colours repeat
    shift: 1.76,    // prism: where in the colour cycle the sheet starts
    split: 0.03,    // prism: red/blue separation
    wobble: 2       // prism: wave height
  };

  var VERT = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';

  var FRAG = [
    'precision highp float;',
    'uniform vec2 uRes; uniform float uTime, uMode, uSize, uWarp, uBright, uGrain, uRibs, uPx, uTilt, uSpread, uBands, uShift, uSplit, uWob;',
    'uniform vec3 uC0, uC1, uC2, uC3;',

    'float hash(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}',
    'float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);',
    '  return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}',

    // soft glow of one pool
    'vec3 pool(vec2 p,float fi,vec3 c,float t,float asp){',
    '  vec2 ctr=vec2(asp*(.5+.46*sin(t*(.21+.07*fi)+fi*2.1)),.5+.42*cos(t*(.17+.05*fi)+fi*1.7));',
    '  vec2 d=p-ctr; return c*exp(-dot(d,d)*uSize);',
    '}',

    // the whole coloured glow field
    'vec3 field(vec2 uv,float t){',
    '  float asp=uRes.x/uRes.y;',
    '  vec2 p=vec2(uv.x*asp,uv.y);',
    '  p+=(vec2(noise(p*1.4+t*.10),noise(p*1.4+7.+t*.12))-.5)*uWarp;',
    '  vec3 c=pool(p,0.,uC1,t,asp)+pool(p,1.,uC2,t,asp)+pool(p,2.,uC3,t,asp)+pool(p,3.,uC1*.6+uC3*.4,t,asp)*.7;',
    '  return 1.-exp(-c*uBright*1.5);',   // soft shoulder so overlaps never blow out
    '}',

    // prism: one tilted sheet of light, wavy, coloured by distance from its centre line
    'vec3 sheet(float d,float t){',
    '  float ph=d*uBands+uShift+t*.04;',
    '  vec3 k=pow(.5+.5*vec3(sin(ph*6.283),sin(ph*6.283+2.094),sin(ph*6.283+4.188)),vec3(3.));',
    '  vec3 c=uC1*k.x+uC2*k.y+uC3*k.z;',
    '  float core=exp(-d*d*uSpread*5.);',
    '  float veil=exp(-abs(d)*2.4)*.09;',
    '  return c*(core*1.4+veil);',
    '}',
    'vec3 prism(vec2 uv,float t){',
    '  float asp=uRes.x/uRes.y;',
    '  vec2 p=(uv-.5)*vec2(asp,1.);',
    '  float cs=cos(uTilt),sn=sin(uTilt); p=vec2(cs*p.x-sn*p.y,sn*p.x+cs*p.y);',
    '  float w=.11*(sin(p.x*1.3+t*.6)+.7*sin(p.x*2.7-t*.45))*uWob',
    '         +.025*uWob*sin(p.x*9.+t*1.3+noise(p*3.+t*.2)*3.);',
    '  float d=p.y-w;',
    '  vec3 c=vec3(sheet(d+uSplit,t).r,sheet(d,t).g,sheet(d-uSplit,t).b);',
    '  c+=(uC1+uC2)*.05*noise(p*2.+t*.1)*exp(-abs(d)*.8);',   // smoky haze
    '  return 1.-exp(-c*uBright*1.8);',
    '}',

    // 4x4 ordered-dither threshold
    'float bayer2(vec2 a){a=floor(a);return fract(a.x/2.+a.y*a.y*.75);}',
    'float bayer4(vec2 a){return bayer2(.5*a)*.25+bayer2(a);}',

    'void main(){',
    '  vec2 uv=gl_FragCoord.xy/uRes;',
    '  float t=uTime;',
    '  vec3 col;',
    '  if(uMode<.5){',                                   // pools
    '    col=field(uv,t);',
    '    vec2 g=fract(gl_FragCoord.xy/14.)-.5;',
    '    col+=smoothstep(.14,0.,length(g))*.03*(.35+dot(col,vec3(.33)));',  // faint dot grid
    '  }else if(uMode<1.5){',                           // fluted glass
    '    float x=uv.x*uRibs, f=fract(x)-.5;',
    '    float cx=(floor(x)+.5)/uRibs;',
    '    vec2 q=vec2(cx+f*.045/(uRibs/16.),uv.y);',
    '    col=field(q,t)*(1.-.5*pow(abs(f)*2.,3.))*(1.05+.25*(1.-abs(f)*2.));',
    '  }else if(uMode<2.5){',                           // grain
    '    col=field(uv,t);',
    '  }else if(uMode>3.5){',                           // prism
    '    col=prism(uv,t);',
    '  }else{',                                         // dither
    '    col=field(uv,t);',
    '    float th=bayer4(gl_FragCoord.xy/uPx);',
    '    col=floor(col*3.+th)/3.;',
    '  }',
    '  col+=uC0;',
    '  float gr=(hash(gl_FragCoord.xy+fract(t)*91.7)-.5);',
    '  col+=gr*uGrain*(uMode>1.5&&uMode<2.5?.28:.08);',
    '  gl_FragColor=vec4(max(col,0.),1.);',
    '}'
  ].join('\n');

  function hex(h) {
    h = h.replace('#', '');
    if (h.length === 3) h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2];
    var n = parseInt(h, 16);
    return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
  }

  function sh(gl, type, src) {
    var s = gl.createShader(type);
    gl.shaderSource(s, src); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
    return s;
  }

  function mount(canvas, options) {
    var opt = Object.assign({}, DEFAULTS, options || {});
    var none = { set: function () {}, destroy: function () {} };
    var gl = canvas.getContext('webgl', { antialias: false, alpha: false, powerPreference: 'low-power' });
    if (!gl) { canvas.classList.add('bg-fallback'); return none; }
    var prog = gl.createProgram();
    try {
      gl.attachShader(prog, sh(gl, gl.VERTEX_SHADER, VERT));
      gl.attachShader(prog, sh(gl, gl.FRAGMENT_SHADER, FRAG));
    } catch (e) { console.error(e); canvas.classList.add('bg-fallback'); return none; }
    gl.linkProgram(prog); gl.useProgram(prog);

    var buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    var loc = gl.getAttribLocation(prog, 'p');
    gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);

    var U = {};
    ['uRes', 'uTime', 'uMode', 'uSize', 'uWarp', 'uBright', 'uGrain', 'uRibs', 'uPx', 'uTilt', 'uSpread', 'uBands', 'uShift', 'uSplit', 'uWob', 'uC0', 'uC1', 'uC2', 'uC3']
      .forEach(function (n) { U[n] = gl.getUniformLocation(prog, n); });

    var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
    var visible = true, hidden = document.hidden, raf = 0, dead = false, last = 0, painted = 0, simT = 20;

    function params() {
      var c = opt.palette.map(hex);
      gl.uniform3fv(U.uC0, c[0]); gl.uniform3fv(U.uC1, c[1]); gl.uniform3fv(U.uC2, c[2]); gl.uniform3fv(U.uC3, c[3]);
      gl.uniform1f(U.uMode, MODES[opt.mode] || 0);
      gl.uniform1f(U.uSize, opt.size); gl.uniform1f(U.uWarp, opt.warp); gl.uniform1f(U.uBright, opt.bright);
      gl.uniform1f(U.uGrain, opt.grain); gl.uniform1f(U.uRibs, opt.ribs); gl.uniform1f(U.uPx, opt.px);
      gl.uniform1f(U.uTilt, opt.tilt); gl.uniform1f(U.uSpread, opt.spread); gl.uniform1f(U.uBands, opt.bands);
      gl.uniform1f(U.uShift, opt.shift); gl.uniform1f(U.uSplit, opt.split); gl.uniform1f(U.uWob, opt.wobble);
    }
    function draw() {
      var dpr = Math.min(window.devicePixelRatio || 1, 1.5) * opt.quality;
      var w = Math.max(2, Math.round(canvas.clientWidth * dpr)), h = Math.max(2, Math.round(canvas.clientHeight * dpr));
      if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
      gl.viewport(0, 0, w, h); gl.uniform2f(U.uRes, w, h);
      gl.uniform1f(U.uTime, simT);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
    function frame(now) {
      raf = 0; if (dead) return;
      if (opt.fps && painted && now - painted < 1000 / opt.fps - 2) { schedule(); return; }
      var dt = last ? Math.min((now - last) / 1000, 0.1) : 0;
      last = now; painted = now; simT += dt * opt.speed; draw(); schedule();
    }
    function schedule() { if (raf || dead || reduce || !visible || hidden || !opt.speed) return; raf = requestAnimationFrame(frame); }

    var io = ('IntersectionObserver' in window) ? new IntersectionObserver(function (e) { visible = e[0].isIntersecting; last = 0; schedule(); }) : null;
    if (io) io.observe(canvas);
    function vis() { hidden = document.hidden; last = 0; schedule(); }
    document.addEventListener('visibilitychange', vis);
    window.addEventListener('resize', draw);

    params(); draw(); schedule();
    return {
      set: function (n) { Object.assign(opt, n); params(); draw(); last = 0; schedule(); },
      destroy: function () {
        dead = true; if (raf) cancelAnimationFrame(raf); if (io) io.disconnect();
        document.removeEventListener('visibilitychange', vis); window.removeEventListener('resize', draw);
        var x = gl.getExtension('WEBGL_lose_context'); if (x) x.loseContext();
      }
    };
  }

  root.BgShader = { mount: mount, defaults: DEFAULTS };
})(window);
