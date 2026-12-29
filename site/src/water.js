// 물: 파도 하나로 수면, 바닥 일렁임, 빛기둥을 모두 계산한다
import * as THREE from 'three';
import { rng } from './abalone.js';
const V3 = THREE.Vector3;
export const TILE = 6;
export const U = { uTime: { value: 0 }, uBod: { value: [new THREE.Vector3(0, 0, 0), new THREE.Vector3(0, 0, 0)] }, uWave: { value: null }, uCaus: { value: null }, uNoise: { value: null },
  uSunA: { value: new V3(0.30, 0.80, -0.52).normalize() }, uSunW: { value: new V3() }, uSunC: { value: new THREE.Color(1, .95, .85) },
  uAbs: { value: new V3(.135, .040, .046) }, uSca: { value: .062 }, uWat: { value: new THREE.Color(.10, .25, .26) },
  uSkyA: { value: new THREE.Color() }, uSkyB: { value: new THREE.Color() }, uCloud: { value: new THREE.Vector3(0, .5, 0) },
  uUnder: { value: 1 }, uSat: { value: 1 }, uDim: { value: 1 }, uVig: { value: 2 }, uFwd: { value: new V3(0, 0, -1) }, uShaft: { value: 1 }, uSpot: { value: new THREE.Vector4(0, -50, 0, .9) }, uBare: { value: 0 }, uSwell: { value: 1 }, uNest: { value: new THREE.Vector4(0, -50, 0, .7) }, uL: { value: 0 } };
{ const s = U.uSunA.value, e = 1 / 1.333; U.uSunW.value.set(s.x * e, Math.sqrt(1 - (s.x * s.x + s.z * s.z) * e * e), s.z * e); }
// 큰 너울: 셰이더와 JS 가 같은 식
const SW = [[.55, .22, .045, 1.9], [-.35, .75, .030, 2.7], [.9, -.6, .018, 3.4], [-1.3, -.5, .012, 4.2]];
export function swell(x, z, t){ let y = 0; for (const [a, b, h, w] of SW) y += h * Math.sin(x * a + z * b + t * w * .8); return y * U.uSwell.value; }
export function makeGLSL(steps){ return `
uniform float uL,uTime,uSca,uUnder,uSat,uDim,uVig,uShaft; uniform sampler2D uCaus,uNoise; uniform vec3 uSunA,uSunW,uSunC,uAbs,uWat,uSkyA,uSkyB,uCloud,uFwd; uniform vec4 uSpot,uNest;
vec2 uwUV(vec3 p){ return p.xz-uSunW.xz/uSunW.y*p.y; }
float uwCaus(vec3 p){ if(p.y>0.) return 1.; vec2 q=uwUV(p); float l=max(0.,uL*.6-p.y*.16-.3);
  float a=textureLod(uCaus,q/${(TILE).toFixed(1)},l).r, b=textureLod(uCaus,vec2(q.x*.8-q.y*.6,q.x*.6+q.y*.8)/${(TILE * 1.47).toFixed(2)}+.37,l).r;
  float c=mix(a,b,.42); float s=1.+1.2*exp(-dot(q-uSpot.xz,q-uSpot.xz)/(uSpot.w*uSpot.w)); float nn=1.-smoothstep(.35,1.1,distance(p,uNest.xyz)/uNest.w); return mix(min(.36+.62*c*c,4.4)*s,.80+.22*min(c,1.8),nn); }
vec3 uwScat(vec3 d,float dep){ float g=mix(.22,1.,smoothstep(-.95,.35,d.y)); float m=max(dot(d,uSunW),0.); g+=.55*pow(m,3.)+1.1*pow(m,14.);
  return uWat*exp(-uAbs*dep*.75)*g; }
vec3 uwSky(vec3 d){ float h=max(d.y,0.); vec3 c=mix(uSkyB,uSkyA,pow(h,.55)); vec2 q=d.xz/(h+.22); vec2 w=vec2(uCloud.x,uCloud.x*.35);
  float n=texture2D(uNoise,q*.055+w).r*.62+texture2D(uNoise,q*.17+w*1.7).g*.38; float k=smoothstep(uCloud.y-.13,uCloud.y+.20,n)*smoothstep(.0,.12,h);
  float m=max(dot(d,uSunA),0.); c=mix(c,mix(uSkyB*1.15,uSkyA*.55,smoothstep(.45,.80,n)),k*.92); return c+uSunC*(.22*pow(m,8.)+.8*pow(m,90.))*(1.-.55*k); }
vec3 uwWater(vec3 col,vec3 P){ vec3 C=cameraPosition,v=P-C; float L=length(v); vec3 d=v/max(L,1e-4); float t0=0.,t1=1.;
  if(uUnder>.5){ if(P.y>0.&&P.y>C.y) t1=clamp(-C.y/(P.y-C.y),0.,1.); } else { t0= P.y>=0.?1.:clamp(C.y/max(1e-4,C.y-P.y),0.,1.); }
  float D=L*(t1-t0), dp=max(0.,-P.y);
  if(D>0.001){ vec3 T=exp(-(uAbs+uSca)*D); col*=exp(-uAbs*dp*.9); float cd=max(0.,-C.y); 
    vec3 S=uwScat(d,cd); float Dm=min(D,15.), j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))), s=0.,w=0.;
    vec3 o=C+d*L*t0; for(int i=0;i<${steps};i++){ float u=(float(i)+.25+.5*j)/${steps}., t=u*sqrt(u)*Dm; vec3 p=o+d*t; float k=sqrt(u)*exp(-t*.13)*exp(p.y*.10), ll=t*.14; vec2 q=uwUV(p);
      float c=textureLod(uCaus,q/21.,uL+4.+ll).r*.6+textureLod(uCaus,q/8.3+.21,uL+4.6+ll).r*.4; c+= .5*exp(-dot(q-uSpot.xz,q-uSpot.xz)/(uSpot.w*uSpot.w*.6)); s+=k*c; w+=k; }
    s/=max(w,1e-3); float m=max(dot(d,uSunW),0.); float sh=mix(1.,clamp(1.+(s-1.)*2.6,.3,3.6),uShaft*(.45+.55*m));
    col=col*T+S*sh*(1.-T); }
  if(uUnder<.5&&P.y>=-.3){ float a=1.-exp(-L*.0042); col=mix(col,uSkyB,a*.85); }
  float l=dot(col,vec3(.25,.65,.10)); col=mix(vec3(l)*vec3(.94,1.,1.02),col,uSat);
  if(uVig<1.9){ float a=acos(clamp(dot(d,uFwd),-1.,1.)); col*=mix(1.,.012,smoothstep(uVig*.45,uVig,a)); }
  return col*uDim; }
`; }
let GL = makeGLSL(8); export function setSteps(n){ GL = makeGLSL(n); } export const waterGLSL = () => GL;
const LFB = THREE.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight ); directLight.color*=uwC;');
const swayV = k => `{ vec3 wp=(modelMatrix*vec4(0.,0.,0.,1.)).xyz;\n#ifdef USE_INSTANCING\n wp=(modelMatrix*instanceMatrix*vec4(0.,0.,0.,1.)).xyz;\n#endif\n float hh=max(0.,transformed.y); float ph=wp.x*.55+wp.z*.8; float a=sin(uTime*.9+ph)+.45*sin(uTime*1.7+ph*1.9+hh*3.); vec2 dir=vec2(.8,.6)*a*${k.toFixed(3)}*pow(hh,1.45); transformed.xz+=dir; transformed.y-=dot(dir,dir)*.6; }`;
// 모든 재질에 물을 입힌다. o: {sway, leaf, rock, soft}
export function uw(m, o = {}){ if (m.userData.uw) return m; m.userData.uw = 1; const prev = m.onBeforeCompile, pk = m.customProgramCacheKey();
  m.customProgramCacheKey = () => pk + '|uw' + JSON.stringify(o) + GL.length + m.type; m.fog = false;
  m.onBeforeCompile = (s, r) => { prev && prev.call(m, s, r); Object.assign(s.uniforms, U, o.uniforms);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vUwP; varying vec3 vUwN; uniform float uTime;'+(o.hand?' attribute float aHand; varying float vHand;':'')+(o.rock?' varying float vSand;':'')+(o.sandA?' attribute float aSand;':''))
      .replace('#include <project_vertex>', (o.sway ? swayV(o.sway) : '') + '\n#include <project_vertex>\n vec4 uwp=vec4(transformed,1.);\n#ifdef USE_INSTANCING\nuwp=instanceMatrix*uwp;\n#endif\nvUwP=(modelMatrix*uwp).xyz;' + (o.hand ? 'vHand=aHand;' : '') + (o.rock ? (o.sandA?'vSand=aSand;':'vSand=0.;')+'vUwN=inverseTransformDirection(transformedNormal,viewMatrix);' : 'vUwN=vec3(0.,1.,0.);'));
    let f = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vUwP; varying vec3 vUwN;\n' + GL + (o.head || ''))
      .replace('#include <lights_fragment_begin>', 'float uwC=uwCaus(vUwP);\n' + LFB).replace('#include <tonemapping_fragment>', 'gl_FragColor.rgb=uwWater(gl_FragColor.rgb,vUwP);\n#include <tonemapping_fragment>');
    if (o.sway) f = f.replace('#include <map_fragment>', '#include <map_fragment>\n{ float cd=distance(cameraPosition,vUwP); if(cd<1.25&&fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))>smoothstep(.55,1.2,cd)) discard; }');
    if (o.leaf) f = f.replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n normal=normalize(mix(normal,normalize((viewMatrix*vec4(uSunW,0.)).xyz),.55));');
    if (o.rock) f = f.replace('#include <map_fragment>', ROCK).replace('#include <normal_fragment_maps>', `{ float fd=exp(-length(vViewPosition)*.05); vec3 rp=vec3(.35*cos(vUwP.x*9.+vUwP.z*17.+texture2D(uNoise,vUwP.xz*.045+vUwP.y*.03).r*26.)*.55,0.,.35*cos(vUwP.x*9.+vUwP.z*17.+texture2D(uNoise,vUwP.xz*.045+vUwP.y*.03).r*26.)); normal=normalize(normal+(viewMatrix*vec4(mix(rkN*2.6,rp*.55,rkS)*fd,0.)).xyz); }`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(.72,.95,rkS);');
    if (o.em) f = f.replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance*=diffuseColor.rgb*uwC0;').replace('#include <color_fragment>', 'float uwC0=.5+.5*uwCaus(vUwP);\n#include <color_fragment>');
    if (o.color) f = f.replace('#include <color_fragment>', '#include <color_fragment>\n' + o.color);
    s.fragmentShader = f; }; return m; }
// 현무암: 세계 좌표 세 방향 투영이라 바닥과 바위가 이어진다. 모래, 석회조류, 짧은 해조 덧칠
const ROCK = `float rkH,rkS; vec3 rkN; { vec3 n=normalize(vUwN), w=pow(abs(n),vec3(5.)); w/=w.x+w.y+w.z; vec3 p=vUwP;
 vec3 a=texture2D(map,p.zy*.62).rgb*w.x+texture2D(map,p.xz*.62).rgb*w.y+texture2D(map,p.xy*.62).rgb*w.z;
 vec3 b=texture2D(map,p.zy*.171+.3).rgb*w.x+texture2D(map,p.xz*.171+.3).rgb*w.y+texture2D(map,p.xy*.171+.3).rgb*w.z;
 vec3 c=a*(.75+2.6*b); rkH=dot(a,vec3(.6))+dot(b,vec3(.8));
 vec3 nx=texture2D(uRn,p.zy*.62).xyz*w.x,ny=texture2D(uRn,p.xz*.62).xyz*w.y,nz=texture2D(uRn,p.xy*.62).xyz*w.z; vec3 mx=texture2D(uRn,p.zy*.171+.3).xyz*w.x,my=texture2D(uRn,p.xz*.171+.3).xyz*w.y,mz=texture2D(uRn,p.xy*.171+.3).xyz*w.z;
 rkN=vec3(0.,nx.y-.5*w.x,nx.x-.5*w.x)+vec3(ny.x-.5*w.y,0.,ny.y-.5*w.y)+vec3(nz.x-.5*w.z,nz.y-.5*w.z,0.)+1.2*(vec3(0.,mx.y-.5*w.x,mx.x-.5*w.x)+vec3(my.x-.5*w.y,0.,my.y-.5*w.y)+vec3(mz.x-.5*w.z,mz.y-.5*w.z,0.)); float cav=nx.z+ny.z+nz.z; c*=.45+1.0*cav;
 vec4 N=texture2D(uNoise,p.xz*.045+p.y*.03), M=texture2D(uNoise,p.xz*.21+p.y*.17); float deep=smoothstep(-4.5,-8.,p.y), up=smoothstep(.35,.85,n.y); float wet=smoothstep(.25,-.05,p.y);
 float mo=up*smoothstep(.44,.62,N.g*.6+M.r*.4)*(1.-.4*deep)*wet; c=mix(c,vec3(.115,.105,.040)*(.35+2.6*rkH*rkH*.5),mo*.72*(1.-uBare*.7));
 float re=smoothstep(.56,.66,N.b*.5+M.g*.5)*wet; c=mix(c,vec3(.23,.075,.075)*(.3+1.1*rkH),re*.55*(1.-uBare*.5));
 float pk=smoothstep(.55-.13*uBare,.63-.10*uBare,M.b*.62+N.r*.38)*wet; c=mix(c,mix(vec3(.42,.25,.25),vec3(.55,.50,.47),uBare*.6)*(.35+1.0*rkH),pk*(.42+.4*uBare));
 { float wb=smoothstep(.92-.80*uBare,1.12-.72*uBare,.55*M.g+.45*N.a+.22*(rkH-.2)+.18*n.y+.12); c=mix(c,mix(vec3(.46,.33,.33),vec3(.66,.64,.60),smoothstep(.35,.62,N.g))*(.30+1.05*rkH),wb*smoothstep(.12,.7,uBare)*.86*wet); }
 rkS=smoothstep(.15,.7,vSand+.5*(rkH-.2)+.3*(M.a-.5))*uSand*wet; vec3 sd=vec3(.40,.37,.31)*(.72+.45*M.r)*(.9+.12*sin(p.x*9.+p.z*17.+N.r*26.)); c=mix(c,sd,rkS); rkH=mix(rkH,.2*sin(p.x*9.+p.z*17.+N.r*26.),rkS);
 float nr=distance(p,uNest.xyz)/uNest.w, ne=1.-smoothstep(.42,1.,nr+.35*(M.r-.5)); c=mix(c,vec3(.020,.024,.024)*(.55+.75*rkH),ne*.93); rkN*=1.-.55*ne; diffuseColor.rgb=c; }`;
// ---------- 파도 높이와 일렁임 질감 ----------
const quadV = 'varying vec2 vUv; void main(){ vUv=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }';
export class WaveField {
  constructor(r, { size = 1024, grid = 224, waves = 56 } = {}){ this.r = r; U.uL.value = Math.log2(size / 512); const R = rng(77), k = [], q = [];
    for (let i = 0; i < waves; i++){ const n = 1 + Math.floor(Math.pow(R(), 1.35) * 25), th = 1.1 + (R() - .5) * 3.6 * (0.55 + n / 26); const nx = Math.round(Math.cos(th) * n), nz = Math.round(Math.sin(th) * n) || 1; const K = 2 * Math.PI / TILE * Math.hypot(nx, nz);
      k.push(new THREE.Vector4(nx, nz, .088 * Math.pow(K, -1.42) * (.5 + R()), R() * 6.28)); q.push(Math.sqrt(9.8 * K) * .8); }
    const rt = () => new THREE.WebGLRenderTarget(size, size, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: true, depthBuffer: false });
    this.wave = rt(); this.caus = rt(); this.wave.texture.anisotropy = 8; this.cam = new THREE.Camera(); const tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3));
    this.m1 = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { k: { value: k }, w: { value: q }, t: { value: 0 } }, vertexShader: quadV, fragmentShader: `varying vec2 vUv; uniform vec4 k[${waves}]; uniform float w[${waves}],t; void main(){ vec3 o=vec3(0.); for(int i=0;i<${waves};i++){ float a=6.2831853*dot(k[i].xy,vUv)+k[i].w-w[i]*t; float s=sin(a),c=cos(a); o.xy+=k[i].xy*(6.2831853/${TILE}.)*k[i].z*c*(1.+.35*s); o.z+=k[i].z*s; } gl_FragColor=vec4(o,1.); }` });
    this.s1 = new THREE.Scene(); const q1 = new THREE.Mesh(tri, this.m1); q1.frustumCulled = false; this.s1.add(q1);
    const mg = .15, ig = new THREE.PlaneGeometry(1 + 2 * mg, 1 + 2 * mg, Math.round(grid * (1 + 2 * mg)), Math.round(grid * (1 + 2 * mg)));
    this.m2 = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, uniforms: { h: { value: this.wave.texture }, f: { value: .95 } }, vertexShader: `uniform sampler2D h; uniform float f; varying vec2 a,b; void main(){ vec2 p=position.xy+.5; vec2 g=textureLod(h,p,0.).xy; a=p; b=p-g*f/${TILE}.; gl_Position=vec4(b*2.-1.,0.,1.); }`,
      fragmentShader: 'varying vec2 a,b; void main(){ vec2 ax=dFdx(a),ay=dFdy(a),bx=dFdx(b),by=dFdy(b); float o=abs(ax.x*ay.y-ax.y*ay.x),n=abs(bx.x*by.y-bx.y*by.x); gl_FragColor=vec4(vec3(min(o/max(n,1e-9),9.)),1.); }' });
    const q2 = new THREE.Mesh(ig, this.m2); q2.frustumCulled = false; this.s2 = new THREE.Scene(); this.s2.add(q2); U.uWave.value = this.wave.texture; U.uCaus.value = this.caus.texture; this.n = 0; }
  update(t){ const r = this.r, x = r.xr.enabled, tg = r.getRenderTarget(), ac = r.autoClear, sh = r.shadowMap.autoUpdate; r.xr.enabled = false; r.shadowMap.autoUpdate = false; r.autoClear = true; const cc = r.getClearColor(new THREE.Color()), ca = r.getClearAlpha(); r.setClearColor(0, 0); this.m1.uniforms.t.value = t;
    r.setRenderTarget(this.wave); r.render(this.s1, this.cam); r.setRenderTarget(this.caus); r.render(this.s2, this.cam); r.setRenderTarget(tg); r.setClearColor(cc, ca); r.xr.enabled = x; r.autoClear = ac; r.shadowMap.autoUpdate = sh; }
}
export function noiseTexture(){ const n = 256, d = new Uint8Array(n * n * 4); for (let c = 0; c < 4; c++){ const R = rng(31 + c), f = new Float32Array(n * n); let tot = 0;
    for (let o = 0, s = 4, a = 1; o < 6; o++, s *= 2, a *= .55){ const g = new Float32Array(s * s).map(() => R()); tot += a; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++){ const u = x / n * s, v = y / n * s, i = u | 0, j = v | 0; let p = u - i, q = v - j; p = p * p * (3 - 2 * p); q = q * q * (3 - 2 * q); const i1 = (i + 1) % s, j1 = (j + 1) % s; f[y * n + x] += a * ((g[j * s + i] * (1 - p) + g[j * s + i1] * p) * (1 - q) + (g[j1 * s + i] * (1 - p) + g[j1 * s + i1] * p) * q); } }
    for (let i = 0; i < n * n; i++) d[i * 4 + c] = Math.max(0, Math.min(255, ((f[i] / tot - .5) * 1.7 + .5) * 255)); }
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.needsUpdate = true; U.uNoise.value = t; return t; }
const SWD = SW.map(([a, b, h, w]) => `sg+=vec2(${a.toFixed(3)},${b.toFixed(3)})*${h}*cos(p.x*${a.toFixed(3)}+p.y*${b.toFixed(3)}+uTime*${(w * .8).toFixed(4)});`).join('');
const SWG = SW.map(([a, b, h, w]) => `y+=${h}*sin(p.x*${a.toFixed(3)}+p.y*${b.toFixed(3)}+uTime*${(w * .8).toFixed(4)});`).join('');
// 수면: 아래에서는 굴절과 전반사(은빛), 위에서는 하늘 반사
export function makeSurface(){ const seg = 128, ring = 90, pos = [0, 0, 0], idx = []; for (let r = 1; r <= ring; r++){ const R = .12 * r + Math.pow(r / ring, 5) * 420; for (let s = 0; s < seg; s++){ const a = s / seg * 6.28318; pos.push(Math.cos(a) * R, 0, Math.sin(a) * R); } }
  for (let s = 0; s < seg; s++){ idx.push(0, 1 + (s + 1) % seg, 1 + s); for (let r = 0; r < ring - 1; r++){ const a = 1 + r * seg + s, b = 1 + r * seg + (s + 1) % seg; idx.push(a, b, a + seg, b, b + seg, a + seg); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx);
  const m = new THREE.ShaderMaterial({ side: THREE.DoubleSide, transparent: true, uniforms: U, vertexShader: `uniform float uTime,uSwell; varying vec3 vP; void main(){ vec4 w=modelMatrix*vec4(position,1.); vec2 p=w.xz; float y=0.; ${SWG} float far=smoothstep(60.,20.,length(position.xz)); w.y=y*uSwell*far; vP=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader: `uniform float uSwell; uniform vec3 uBod[2]; varying vec3 vP; uniform sampler2D uWave;\n${waterGLSL()}
    void main(){ vec3 V=vP-cameraPosition; float L=length(V); vec3 d=V/L; vec2 p=vP.xz; 
      vec2 g=texture2D(uWave,p/${TILE}.).xy*.62+texture2D(uWave,vec2(p.x*.8-p.y*.6,p.x*.6+p.y*.8)/17.3).xy*vec2(.5)+texture2D(uWave,p.yx/2.13+.4).xy*.30*smoothstep(12.,2.,L);
      if(uUnder<.5){ vec2 sg=vec2(0.); ${SWD} g+=sg*uSwell*smoothstep(60.,20.,L); } // 너울의 기울기까지 넣어야 물마루 끝이 하늘빛으로 이어진다(판 모서리처럼 끊기던 것)
      vec3 n=normalize(vec3(-g.x,1.,-g.y)); vec3 col; float al=1.;
      if(uUnder>.5){ vec3 nn=-n; vec3 r=refract(d,nn,1.333); float ci=max(dot(d,n),0.); vec3 rl=reflect(d,nn); if(rl.y>0.) rl.y=-rl.y;
        vec3 R=uwScat(rl,0.)*mix(.55,1.35,smoothstep(-.9,.0,rl.y)); float F=1.; vec3 S=vec3(0.);
        if(dot(r,r)>.01){ float ct=dot(r,n); float a=(1.333*ci-ct)/(1.333*ci+ct), b=(ci-1.333*ct)/(ci+1.333*ct); F=clamp(.5*(a*a+b*b),0.,1.); r=normalize(r); r.y=abs(r.y); float s=max(dot(r,uSunA),0.); S=uwSky(r); S=S*(.35+.75*dot(S,vec3(.33)))+uSunC*(22.*smoothstep(.9980,.9997,s)+2.2*pow(s,220.)); }
        col=mix(S,R,F); }
      else { float nv=min(1.,max(dot(-d,n),.02)+.085+.05*smoothstep(5.,60.,L)); float F=.02+.98*pow(1.-nv,5.); vec3 r=reflect(d,n); r.y=abs(r.y); float s=max(dot(r,uSunA),0.); vec3 sk=uwSky(r)+uSunC*(18.*pow(s,900.)+1.1*pow(s,60.));
        vec3 bd=uWat*(.42+.7*max(0.,g.x*uSunA.x+g.y*uSunA.z+.25)); col=mix(bd,sk,F); float fo=smoothstep(.80,1.0,texture2D(uNoise,p*.6+uTime*.01).r+.45*length(g)); col=mix(col,uSkyB*.8,fo*.03); al=mix(.80,1.,smoothstep(.02,.5,F)+smoothstep(4.,14.,L)); al=min(al,1.);
        // 몸이 물에 닿는 자리: 잔물결이 퍼지고 물이 맑아져 물속 몸으로 이어진다
        for(int i=0;i<2;i++){ float bd2=length(p-uBod[i].xy), bk=uBod[i].z*smoothstep(.75,.18,bd2); al=mix(al,al*.42,bk); col+=uSkyB*.10*uBod[i].z*smoothstep(.5,1.,sin(bd2*34.-uTime*3.2))*smoothstep(.62,.22,bd2)*smoothstep(.10,.2,bd2); } }
      gl_FragColor=vec4(uwWater(col,vP),al);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` });
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = 5; return mesh; }
// 하늘과 먼 물, 먼 땅
export function makeDome(){ const m = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: U, vertexShader: 'varying vec3 vP; void main(){ vP=position; vec4 p=projectionMatrix*viewMatrix*vec4(cameraPosition+position,1.); gl_Position=p.xyww; }',
    fragmentShader: `varying vec3 vP;\n${waterGLSL()}
    void main(){ vec3 d=normalize(vP); vec3 c;
      if(uUnder>.5) c=uwWater(vec3(0.),cameraPosition+d*min(60.,d.y>.01?-cameraPosition.y/d.y:60.));
      else { c=uwSky(d); float s=max(dot(d,uSunA),0.); c+=uSunC*12.*smoothstep(.9993,.9998,s);
        float a=atan(d.x,d.z); float hh=.012+.020*texture2D(uNoise,vec2(a*.35,.3)).r+.085*exp(-pow((a-.55)/.62,2.))*(.9+.2*texture2D(uNoise,vec2(a*1.1,.7)).g); hh*=smoothstep(1.75,1.2,abs(a-.1));
        c=mix(c,mix(uSkyB*.70,uSkyA*.42,.45),smoothstep(hh,hh-.0025,d.y)*step(.004,hh)); if(d.y<0.) c=uSkyB; c=uwWater(c,cameraPosition+d); }
      gl_FragColor=vec4(c,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` }); const q = new THREE.Mesh(new THREE.SphereGeometry(5, 40, 24), m); q.frustumCulled = false; q.renderOrder = 3; return q; }
// 떠다니는 알갱이: 카메라를 감싸며 돈다
export function makeSnow(n){ const R = rng(5), p = new Float32Array(n * 3), s = new Float32Array(n); for (let i = 0; i < n; i++){ p.set([R() * 12, R() * 8, R() * 12], i * 3); s[i] = Math.pow(R(), 4) * .012 + .0022; } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('s', new THREE.BufferAttribute(s, 1));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...U, uPx: { value: 900 } }, vertexShader: `attribute float s; uniform float uTime,uPx; varying vec3 vP; varying float vA; void main(){ vec3 b=vec3(12.,8.,12.); vec3 q=position+vec3(sin(uTime*.23+position.y*2.)*.35,-uTime*.03,uTime*.05+cos(uTime*.19+position.x*2.)*.3); q=mod(q-cameraPosition+b*.5,b)-b*.5+cameraPosition; vP=q; vec4 v=viewMatrix*vec4(q,1.); gl_Position=projectionMatrix*v; float d=max(.2,-v.z); gl_PointSize=clamp(uPx*s/d,1.,14.); vA=smoothstep(6.,3.5,d)*smoothstep(.25,.7,d)*step(q.y,-.03)*min(1.,uPx*s/d); }`,
    fragmentShader: `varying vec3 vP; varying float vA;\n${waterGLSL()}\nvoid main(){ float r=length(gl_PointCoord-.5); float a=smoothstep(.5,.1,r)*vA*.42; if(uUnder<.5||a<.005) discard; vec3 c=uWat*3.2*(.35+.6*uwCaus(vP)); gl_FragColor=vec4(uwWater(c,vP),a);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` }); const q = new THREE.Points(g, m); q.frustumCulled = false; q.renderOrder = 6; return q; }
// 물방울과 거품: 물속에서는 뜨고 물 위에서는 떨어진다
export class Bubbles { constructor(n = 260){ this.n = n; this.i = 0; this.v = []; const g = this.g = new THREE.BufferGeometry(); this.p = new Float32Array(n * 3).fill(-99); this.s = new Float32Array(n); this.l = new Float32Array(n); g.setAttribute('position', new THREE.BufferAttribute(this.p, 3)); g.setAttribute('s', new THREE.BufferAttribute(this.s, 1)); for (let i = 0; i < n; i++) this.v.push(new V3());
    this.m = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...U, uPx: { value: 900 } }, vertexShader: 'attribute float s; uniform float uPx; varying vec3 vP; void main(){ vP=position; vec4 v=viewMatrix*vec4(position,1.); gl_Position=projectionMatrix*v; gl_PointSize=min(90.,uPx*s/max(.12,-v.z)); }', fragmentShader: `varying vec3 vP;\n${waterGLSL()}\nvoid main(){ vec2 q=gl_PointCoord*2.-1.; float r=length(q); if(r>1.) discard; float rim=smoothstep(.55,.95,r)*smoothstep(1.,.93,r); float hi=smoothstep(.35,.0,length(q-vec2(-.3,-.4))); vec3 c=uWat*2.+uSkyB*(.9*rim+1.6*hi); gl_FragColor=vec4(uwWater(c,vP),.12+.6*rim+.7*hi);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` })); this.m.frustumCulled = false; this.m.renderOrder = 7; }
  emit(p, k, spread = .1, size = .012, up = .5){ for (let a = 0; a < k; a++){ const i = this.i = (this.i + 1) % this.n; this.p[i * 3] = p.x + (Math.random() - .5) * spread; this.p[i * 3 + 1] = p.y + (Math.random() - .5) * spread; this.p[i * 3 + 2] = p.z + (Math.random() - .5) * spread; this.s[i] = size * (.35 + Math.random() * Math.random() * 1.6); this.l[i] = 6; this.v[i].set((Math.random() - .5) * spread * 3, up * (.6 + Math.random() * .8), (Math.random() - .5) * spread * 3); } }
  update(dt, t){ for (let i = 0; i < this.n; i++){ if (this.l[i] <= 0) continue; this.l[i] -= dt; const y = this.p[i * 3 + 1], v = this.v[i]; if (y > .02){ v.y -= 9.8 * dt; } else { v.x *= 1 - dt * 2; v.z *= 1 - dt * 2; v.y += (.45 + this.s[i] * 12 - v.y) * dt * 3; if (y > -.03 && v.y > 0 && v.y < 1.4) this.l[i] = 0; }
      this.p[i * 3] += (v.x + Math.sin(t * 9 + i) * .05) * dt; this.p[i * 3 + 1] += v.y * dt; this.p[i * 3 + 2] += v.z * dt; if (this.l[i] <= 0) this.p[i * 3 + 1] = -99; } this.g.attributes.position.needsUpdate = this.g.attributes.s.needsUpdate = true; } }
