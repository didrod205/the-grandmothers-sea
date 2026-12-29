// 남긴 것이 다음 세대의 모양이 된다.
// 전복마다 모양 유전자 열한 개. 잠수와 잠수 사이에 그때 남아 있던 개체들만 부모가 된다. 가져간 것은 자손이 없다.
// 규칙: 색(kind)과 가장자리 물결(ruffle, rfreq)은 어미 하나에게서, 나머지는 하나씩 어미나 아비에게서 온다. 조금씩 바뀐다.
// 남은 개체는 모두 적어도 한 번 어미가 된다. 그래서 색이 사라지는 것은 그 색을 다 가져갔을 때뿐이다.
// 한 세대는 6년으로 정했다(성숙 약 3살 이상, 수명 10~15년 사이. sources.md). 잠수 사이 12, 12, 18, 22년 = 2, 2, 3, 4세대.
import { rng } from './abalone.js';
export const GENES = ['kind', 'ruffle', 'rfreq', 'aspect', 'skew', 'dome', 'lump', 'growth', 'gfreq', 'rays', 'shade'];
export const GENS = [0, 2, 2, 3, 4], ROOM = 12;
export const KINDS = [
  { name: 'amber', c: [1.62, 1.02, .52] }, { name: 'green', c: [.80, .90, .64] }, { name: 'red', c: [1.34, .62, .48] }, { name: 'pale', c: [2.45, 2.3, 2.0] }, { name: 'blue', c: [.64, .80, 1.00] }];
const MUM = new Set(['kind', 'ruffle', 'rfreq']);
const LIM = { ruffle: [.006, .10], rfreq: [5, 16], aspect: [.72, 1.28], skew: [-.14, .14], dome: [.66, 1.5], lump: [.006, .036], growth: [.003, .018], gfreq: [20, 48], rays: [0, 1], shade: [.75, 1.3] };
//            색, 물결, 물결 수, 폭 비, 비틀림, 등 높이, 울퉁, 나이테 골, 나이테 수, 빗살, 밝기
const FAM = [[0, .018, 8, 1.00, .00, 1.00, .012, .005, 32, .85, 1.05], [1, .088, 8, 1.08, .05, .84, .014, .004, 28, .05, 1.0], [2, .010, 6, .75, -.06, 1.02, .009, .006, 40, .0, 1.0], [3, .022, 7, .98, .03, 1.42, .010, .017, 24, .0, 1.0], [4, .046, 15, 1.25, -.03, .70, .033, .005, 44, .15, 1.0]];
const FOUND = [0, 1, 2, 3, 4, 2, 1, 4, 3, 0]; // 1962년의 열 마리. 0번이 홈 있는 전복
const fix = (g, r, m) => { for (const k in LIM){ const [a, b] = LIM[k]; g[k] = Math.min(b, Math.max(a, g[k] + (r() + r() - 1) * m * (b - a))); } g.rfreq = Math.round(g.rfreq); return g; };
export function founders(){ const r = rng(1962); return FOUND.map(f => ({ g: fix(Object.fromEntries(GENES.map((k, i) => [k, FAM[f][i]])), r, .07), from: null, taken: false })); }
// 앞 해에 남은 것들(live)에서 다음 해의 무리를 낳는다. 돌려주는 from 은 유전자마다 앞 해의 몇 번에게서 왔는지
export function breed(prev, gens, year){ const live = prev.map((p, i) => ({ p, i })).filter(x => !x.p.taken); if (!live.length) return [];
  let h = year * 131; for (const x of live) h = (h * 33 + x.i + 1) >>> 0; const r = rng(h % 1e6 + 1);
  const notch = live[0].i === 0 && prev[0].notch !== false; // 홈 있는 것이 남았으면 그 어미 줄기를 첫 자리에 둔다
  let pop = live.map(x => ({ g: { ...x.p.g }, from: Object.fromEntries(GENES.map(k => [k, x.i])) }));
  for (let n = 0; n < gens; n++){ const N = Math.min(notch ? ROOM : ROOM - 1, pop.length * 2), next = [];
    for (let c = 0; c < N; c++){ const a = c % pop.length; let b = a; if (pop.length > 1) while (b === a) b = Math.floor(r() * pop.length); const A = pop[a], B = pop[b], g = {}, from = {};
      for (const k of GENES){ const s = MUM.has(k) || r() < .5 ? A : B; g[k] = s.g[k]; from[k] = s.from[k]; } next.push({ g: fix(g, r, .035), from }); } pop = next; }
  return pop.map((p, i) => ({ g: p.g, from: p.from, taken: false, notch: notch && i === 0 })); }
// 유전자 몇 개가 누구에게서 왔나: [[앞 해 번호, 개수], ...] 많은 순
export function shares(x){ if (!x.from) return []; const m = {}; for (const k of GENES) m[x.from[k]] = (m[x.from[k]] || 0) + 1; return Object.entries(m).map(([i, n]) => [+i, n]).sort((a, b) => b[1] - a[1]); }
export const kindsIn = row => new Set(row.map(x => x.g.kind));
