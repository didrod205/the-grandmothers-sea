// 전복 개체 변형: AI(Meshy) 원본 껍데기 하나에서 씨앗 번호와 나이로 서로 다른 개체를 만든다.
// 같은 seed 는 언제나 같은 개체이고 age 만 올리면 같은 전복이 자란 모습이 된다.
// 껍데기 좌표: 길이 1, 등 +Y, 긴 축 X(앞 +X), 정점(나선 꼭지)은 APEX. 결과 Group 의 scale 이 실제 길이(m).
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { KINDS } from './lineage.js';
const APEX = [-0.395, -0.056], W = 0.68;
export const NOTCH_ANGLE = 0.95;
export function rng(seed){ let a = (seed * 2654435761) >>> 0 || 1; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
// 나이(년) -> 각장(m). 미에현 자료: 1살 3cm, 2살 7, 3살 9, 4살 11, 5살 12, 6살 13, 극한 16.9
const LEN = [0.008, 0.03, 0.07, 0.09, 0.11, 0.12, 0.13, 0.137, 0.143, 0.147, 0.151, 0.154, 0.156, 0.158, 0.159, 0.160];
export function lengthAt(age){ const i = Math.min(LEN.length - 2, Math.floor(age)); return LEN[i] + (LEN[i + 1] - LEN[i]) * Math.min(1, age - i); }
export function abaloneParams(seed, { age, notch = false, g = null } = {}){
  const r = rng(seed); const a = age ?? 3 + r() * 9; const old = Math.min(1, Math.max(0, (a - 3) / 9));
  const p = { seed, age: a, notch, old, length: lengthAt(a) * (0.93 + 0.14 * r()), aspect: 0.90 + 0.22 * r(), dome: 0.82 + 0.42 * r(), skew: (r() - 0.5) * 0.16,
    ruffle: 0.012 + 0.030 * r(), rfreq: 7 + Math.floor(r() * 9), rph: r() * 6.28, lump: 0.010 + 0.022 * r(), growth: 0.004 + 0.007 * r(), gfreq: 26 + 20 * r(),
    hue: r(), dark: 0.75 + 0.45 * r(), coral: Math.min(0.75, 0.05 + 0.50 * old * (0.35 + r()) ), algae: 0.15 + 0.7 * r() * (0.4 + 0.6 * old), off: [r() * 50, r() * 50, r() * 50],
    barnacles: Math.round((notch ? 3 : 2) + 20 * old * old * r()) };
  if (notch) Object.assign(p, { length: .150 + .019 * Math.min(1, Math.max(0, (a - 9) / 5)),  aspect: 1.02, dome: 1.04, ruffle: 0.018, coral: 0.24 + 0.2 * old, algae: 0.25, dark: 1.05, hue: 0.42 });
  // 유전자가 있으면 모양과 색은 거기서 온다. 나이, 따개비, 붉은 석회조류는 나이와 자리의 일이라 유전되지 않는다
  if (g) Object.assign(p, { aspect: g.aspect, skew: g.skew, dome: g.dome, ruffle: g.ruffle, rfreq: g.rfreq, lump: g.lump, growth: g.growth, gfreq: g.gfreq, rays: g.rays, dark: g.shade, tint: KINDS[g.kind].c, coral: Math.min(.20, p.coral * .5), algae: .12, barnacles: Math.round(p.barnacles * .5), length: Math.min(.169, p.length) });
  return p;
}
const n3 = (x, y, z) => Math.sin(x * 1.7 + Math.sin(y * 2.3) * 1.3 + z) * Math.cos(y * 1.9 - z * 1.3 + Math.sin(x * 1.1)) ;
export function notchField(x, z){ // 0..1 홈 세기, 상처 줄 세기
  const th = Math.atan2(z / W, x), rn = Math.hypot(x, z / W) / 0.5; let d = th - NOTCH_ANGLE; d = Math.atan2(Math.sin(d), Math.cos(d));
  const cut = Math.exp(-((d / 0.29) ** 2)) * THREE.MathUtils.smoothstep(rn, 0.45, 1.0);
  const ex = Math.cos(NOTCH_ANGLE) * 0.5, ez = Math.sin(NOTCH_ANGLE) * 0.5 * W; const vx = ex - APEX[0], vz = ez - APEX[1], L2 = vx * vx + vz * vz;
  const t = ((x - APEX[0]) * vx + (z - APEX[1]) * vz) / L2; const dist = Math.abs((x - APEX[0]) * vz - (z - APEX[1]) * vx) / Math.sqrt(L2);
  const scar = Math.exp(-((dist / (0.022 + 0.030 * Math.max(0, t))) ** 2)) * THREE.MathUtils.smoothstep(t, 0.35, 0.8);
  return [cut, scar];
}
function deform(geo, p, isFoot){
  const g = geo.clone(); const src = g.attributes.position; const pos = new THREE.BufferAttribute(new Float32Array(src.count * 3), 3), cut = new Float32Array(src.count);
  for (let i = 0; i < src.count; i++){
    let x = src.getX(i), y = src.getY(i), z = src.getZ(i); const th = Math.atan2(z / W, x), rn = Math.min(1.08, Math.hypot(x, z / W) / 0.5); const edge = THREE.MathUtils.smoothstep(rn, 0.62, 1.0);
    const g0 = Math.hypot(x - APEX[0], (z - APEX[1]) / 0.8); let k = 1, dy = 0;
    if (!isFoot || rn > 0.8){
      const w = Math.sin(th * p.rfreq + p.rph) * 0.6 + Math.sin(th * (p.rfreq * 2 + 3) + p.rph * 2) * 0.4; k += p.ruffle * w * edge; dy += p.ruffle * 0.55 * Math.sin(th * p.rfreq + p.rph + 1) * edge;
      if (p.notch){ const [c, s] = notchField(x, z); k -= 0.50 * c; cut[i] = c; if (!isFoot && y > 0.01) dy -= 0.020 * s; if (!isFoot) dy += 0.018 * Math.exp(-(((Math.abs(th - NOTCH_ANGLE) - 0.38) / 0.10) ** 2)) * edge; }
    }
    if (!isFoot && y > 0.004){ const f = Math.min(1, y / 0.05); dy += f * p.lump * n3(x * 7 + p.off[0], z * 8 + p.off[1], p.off[2]); dy += f * p.growth * Math.sin(g0 * p.gfreq + 2.0 * n3(x * 3, z * 3 + p.off[1], 1)) * (0.35 + 0.65 * rn); }
    x *= k; z *= k; z = z * p.aspect + x * p.skew * (z > 0 ? 1 : 0.6) * Math.abs(z); y = (y > 0 ? y * p.dome : y) + dy; pos.setXYZ(i, x, y, z);
  }
  g.setAttribute('position', pos); g.setAttribute('aCut', new THREE.BufferAttribute(cut, 1)); g.deleteAttribute('normal'); if (g.attributes.tangent) g.deleteAttribute('tangent');
  // 질감 이음매에서 갈라지지 않게 같은 자리 꼭짓점의 법선을 모은다
  g.computeVertexNormals(); const n = g.attributes.normal, map = new Map(); for (let i = 0; i < pos.count; i++){ const key = [src.getX(i), src.getY(i), src.getZ(i)].map(v => Math.round(v * 2e4)).join(); (map.get(key) || map.set(key, []).get(key)).push(i); }
  const v = new THREE.Vector3(), t = new THREE.Vector3(); for (const l of map.values()) if (l.length > 1){ v.set(0, 0, 0); for (const i of l) v.add(t.fromBufferAttribute(n, i)); v.normalize(); for (const i of l) n.setXYZ(i, v.x, v.y, v.z); }
  g.computeBoundingSphere(); return g;
}
const GLSL = `
float ah(vec3 p){ p=fract(p*.3183099+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float an(vec3 x){ vec3 i=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(mix(mix(ah(i),ah(i+vec3(1,0,0)),f.x),mix(ah(i+vec3(0,1,0)),ah(i+vec3(1,1,0)),f.x),f.y),mix(mix(ah(i+vec3(0,0,1)),ah(i+vec3(1,0,1)),f.x),mix(ah(i+vec3(0,1,1)),ah(i+vec3(1,1,1)),f.x),f.y),f.z); }
float af(vec3 p){ return .5*an(p)+.27*an(p*2.1)+.15*an(p*4.3)+.08*an(p*9.); }`;
export function abaloneMaterial(base, p){
  const m = base.clone(); const u = { uC: { value: new THREE.Vector4(p.coral, p.algae, p.dark, p.hue) }, uO: { value: new THREE.Vector3(...p.off) }, uG: { value: new THREE.Vector3(p.gfreq, p.notch ? 1 : 0, p.old) }, uT: { value: new THREE.Vector4(...(p.tint || [1, 1, 1]), p.tint ? 1 : 0) }, uR: { value: p.rays || 0 } };
  m.userData.u = u; m.customProgramCacheKey = () => 'abalone3';
  m.onBeforeCompile = s => { Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float aCut; varying float vCut; varying vec3 vAP; varying float vUp;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvCut=aCut; vAP=position; vUp=normal.y;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vAP; varying float vUp; varying float vCut; uniform vec4 uC,uT; uniform vec3 uO,uG; uniform float uR;\n' + GLSL)
     .replace('#include <map_fragment>', `#include <map_fragment>
      float dors = step(.5, 1.-vMapUv.y); vec3 q=vAP*9.+uO; float g0=length((vAP.xz-vec2(${APEX[0]},${APEX[1]}))/vec2(1.,.8));
      vec3 c=diffuseColor.rgb; float lum=dot(c,vec3(.3,.6,.1));
      vec3 tint=mix(vec3(.62,.80,.62),vec3(1.10,.78,.58),uC.w); vec3 d=mix(vec3(lum),c,.75)*tint*1.25*uC.z;
      if(uT.w>.5){ float ll=.10+.90*smoothstep(.0,.42,lum); float ay=atan((vAP.z-vec2(${APEX[0]},${APEX[1]}).y)/.8,vAP.x-vec2(${APEX[0]},${APEX[1]}).x); float ry=smoothstep(.15,.75,sin(ay*17.+1.6*af(q*.5)))*smoothstep(.10,.30,g0)*uR; d=ll*uT.rgb*.40*uC.z*(.82+.36*af(q*.7)); d=mix(d,ll*vec3(1.75,1.62,1.30)*.42,ry*.8); }
      float ring=sin(g0*uG.x*1.5+3.*af(q*.4)); d*=1.-.22*smoothstep(.2,1.,ring);
      float al=smoothstep(.62-.20*uC.y,.85-.20*uC.y,af(q*.8+7.)); d=mix(d,vec3(.075,.092,.030)*(.6+lum*3.),al*.6);
      float co=af(q*.55+21.); float cm=smoothstep(.70-.24*uC.x,.735-.24*uC.x,co+.14*(af(q*4.)-.5)); vec3 cc=mix(vec3(.25,.095,.10),vec3(.46,.27,.25),smoothstep(.3,.7,af(q*5.)))*(.45+2.2*lum); d=mix(d,cc,cm*.92);
      vec2 ne=vec2(${(Math.cos(NOTCH_ANGLE) * 0.5).toFixed(4)},${(Math.sin(NOTCH_ANGLE) * 0.5 * W).toFixed(4)}), na=vec2(${APEX[0]},${APEX[1]}), nv=ne-na; float nt=dot(vAP.xz-na,nv)/dot(nv,nv); float nd=abs((vAP.x-na.x)*nv.y-(vAP.z-na.y)*nv.x)/length(nv);
      float sc=smoothstep(1.,.55,nd/(.010+.034*max(0.,nt))+1.1*(af(q*3.)-.5))*smoothstep(.40,.85,nt)*uG.y; d=mix(d,vec3(.42,.335,.22)*(.45+2.6*lum)*(.75+.5*af(q*5.)),sc*(.45+.45*nt));
      float na2=smoothstep(.10,.19,vCut+.05*(af(q*3.)-.5)); vec3 pe=vec3(.62,.70,.66)+.16*cos(vec3(0.,2.1,4.2)+vAP.x*34.+vAP.z*27.); d=mix(d,pe,na2); 
      diffuseColor.rgb=mix(c*mix(1.,.06,smoothstep(.0,.25,vUp)),d,dors); float abR=cm*dors*(1.-na2);`)
     .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor=mix(.22,mix(mix(.70,.92,abR),.25,na2),dors);'); };
  return m;
}
// GLTFLoader 결과에서 껍데기와 살을 꺼낸다. meshopt 양자화된 좌표를 길이 1 좌표로 되돌리는 일을 여기서 한다(반드시 이 함수를 쓴다)
export function prepareAbalone(gltf){ gltf.scene.updateMatrixWorld(true); const s = {};
  gltf.scene.traverse(o => { if (!o.isMesh) return; const g = new THREE.BufferGeometry(); if (o.geometry.index) g.setIndex(o.geometry.index.clone());
    for (const k of ['position', 'uv', 'color']){ const a = o.geometry.attributes[k]; if (!a) continue; const f = new Float32Array(a.count * a.itemSize); for (let i = 0; i < a.count; i++) for (let c = 0; c < a.itemSize; c++) f[i * a.itemSize + c] = a.getComponent(i, c); g.setAttribute(k, new THREE.BufferAttribute(f, a.itemSize)); }
    g.applyMatrix4(o.matrixWorld); s[/foot/.test(o.name + o.parent.name) ? 'foot' : 'shell'] = { geometry: g, material: o.material }; }); return s; }
let barn; function barnacleGeo(){ if (barn) return barn; const pts = [[0.001, 0.0], [1, 0], [0.80, 0.35], [0.52, 0.72], [0.36, 0.70], [0.30, 0.42], [0.001, 0.40]].map(a => new THREE.Vector2(...a)); barn = new THREE.LatheGeometry(pts.slice(1), 9); barn.deleteAttribute('uv'); return barn; }
export function buildAbalone(src, p){ // src = { shell: Mesh, foot: Mesh }
  const grp = new THREE.Group(); const sg = deform(src.shell.geometry, p, false); const shell = new THREE.Mesh(sg, abaloneMaterial(src.shell.material, p)); shell.name = 'shell'; grp.add(shell);
  const foot = new THREE.Mesh(deform(src.foot.geometry, p, true), src.foot.material); foot.name = 'foot'; grp.add(foot);
  const r = rng(p.seed + 977), pos = sg.attributes.position, nor = sg.attributes.normal, L = []; let tries = 0; const c0 = [r() * 0.6 - 0.2, r() * 0.4 - 0.2];
  while (L.length < p.barnacles && tries++ < 900){ const i = Math.floor(r() * pos.count); if (nor.getY(i) < 0.35 || pos.getY(i) < 0.05) continue; const x = pos.getX(i), z = pos.getZ(i); if (Math.hypot(x - c0[0], z - c0[1]) > 0.13 + 0.25 * r()) continue;
    const s = 0.010 + 0.016 * r(); const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(nor.getX(i), nor.getY(i), nor.getZ(i))); L.push(barnacleGeo().clone().applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(x, pos.getY(i) - 0.002, z), q, new THREE.Vector3(s, s * (0.8 + 0.6 * r()), s)))); }
  if (L.length){ const b = new THREE.Mesh(mergeGeometries(L), src.barnacleMat || (src.barnacleMat = new THREE.MeshStandardMaterial({ color: 0xa39b8a, roughness: 0.95, side: THREE.DoubleSide }))); b.name = 'barnacles'; grp.add(b); }
  grp.scale.setScalar(p.length); grp.userData.abalone = p; return grp;
}
