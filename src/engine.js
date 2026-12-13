// 3쿠션 길 찾기 계산 엔진 — 페이지와 워커가 같이 씀 (문자열로 워커에 넣음)
const TABLE = { W: 2.844, H: 1.422, R: 0.03075 };
// 값의 근거 (2026-12-13): 구름 저항 · 옆 회전 감소는 캐롬 측정값(Han 2005, 약 0.004 · 0.12~0.15) 쪽으로, 당점 한계는 큐 미스 한계 0.5R(Alciatore TP A-30),
// 밀림은 TP A-31 식에 공/큐 끝 질량비 30 을 넣음(캐롬 큐 측정값은 없어 포켓볼 값을 빌림). 쿠션 반발 · 공끼리 반발은 그대로.
// 쿠션: 날 높이 37 mm 라 공 중심보다 6.25 mm 위에서 닿는다 (sinθ = 6.25/30.75). 충격은 그 비스듬한 방향으로 들어가고,
//   마찰은 옆 방향(t)과 위아래 방향(m) 두 갈래로 걸린다 — Han (2005) 의 쿠션 모델. eCush 는 이 모델의 접촉 방향 반발(캐롬 0.85).
// 공끼리: 마찰 계수 = 0.00995 + 0.108·exp(−1.088·미끄럼 속도) — Alciatore TP A-14. 두께에 따라 밀려 나가는 각과 회전 옮김이 생긴다.
const PHY = { g: 9.81, muS: 0.2, muR: 0.005, eBall: 0.94, eCush: 0.85, muC: 0.2, cSin: 0.2033, cCos: 0.9791, eDecay: 0.14, tipMax: 0.5, endMass: 30 };
const speedOf = p => 0.6 * p - 0.1;

// 한 번 치기. rec>0 이면 rec 걸음마다 위치 기록 (재생용). early=true 면 판정 끝나는 즉시 멈춤 (검색용)
function simulate(pos, shot, dt, rec, early) {
  const { W, H, R } = TABLE, P = PHY, g = P.g;
  const b = pos.map(p => ({ x: p.x, y: p.y, vx: 0, vy: 0, sx: 0, sy: 0, E: 0 }));
  const V = speedOf(shot.power), tx = shot.tipX / 3 * P.tipMax, ty = shot.tipY / 3 * P.tipMax;
  const bq = tx, ang = shot.angle + Math.atan(2.5 * bq * Math.sqrt(1 - bq * bq) / (1 + P.endMass + 2.5 * (1 - bq * bq))), dx = Math.cos(ang), dy = Math.sin(ang);   // 밀림: Alciatore TP A-31
  b[0].vx = V * dx; b[0].vy = V * dy; b[0].sx = 2.5 * V * ty * dx; b[0].sy = 2.5 * V * ty * dy; b[0].E = 2.5 * V * tx;
  const frames = [], ev = [];
  let t = 0, step = 0, first = -1, second = -1, cush = 0, fail = false;
  const snap = () => { const f = new Float32Array(6); for (let i = 0; i < 3; i++) { f[i * 2] = b[i].x; f[i * 2 + 1] = b[i].y; } frames.push(f); };
  if (rec) snap();
  const cushion = (o, i, nx, ny, side) => {
    const vn = o.vx * nx + o.vy * ny; if (vn <= 0) return;
    const tX = -ny, tY = nx, vt = o.vx * tX + o.vy * tY, st = o.sx * tX + o.sy * tY, sn = o.sx * nx + o.sy * ny, cc = P.cCos, cs = P.cSin;
    const wt = vt + o.E * cc + st * cs, wm = -(cs * vn + sn), Pn = (1 + P.eCush) * vn * cc, Fmax = P.muC * Pn;   // 닿는 점의 미끄럼(옆 · 위아래)과 수직 충격
    // 옆 방향과 위아래 방향 마찰을 따로 한도에 건다. Han 의 식은 둘을 한 벡터로 묶는데, 그러면 옆 회전이 많을 때 앞 회전이 거의 안 죽어
    //   역회전이 오히려 길게 나오는(경험과 반대) 결과가 나와서 이렇게 둠 — 실측으로 맞춘 것은 아님
    const Ft = Math.max(-Fmax, Math.min(Fmax, -wt / 3.5)), Fm = Math.max(-Fmax, Math.min(Fmax, -wm / 3.5));
    const vt2 = vt + Ft, vn2 = Math.min(vn - Pn * cc - Fm * cs, -0.05 * vn), E0 = o.E;
    if (i === 0 && second < 0) { ev.push({ k: 'c', side, x: o.x, y: o.y, t, run: o.E === 0 ? 0 : (o.E * vt < 0 ? 1 : -1) }); cush++; }
    o.E += 2.5 * Ft * cc; const st2 = st + 2.5 * Ft * cs, sn2 = sn - 2.5 * Fm;
    o.vx = vn2 * nx + vt2 * tX; o.vy = vn2 * ny + vt2 * tY; o.sx = sn2 * nx + st2 * tX; o.sy = sn2 * ny + st2 * tY;
  };
  const maxT = early ? 9 : 25;
  while (t < maxT) {
    let any = false;
    for (let i = 0; i < 3; i++) {
      const o = b[i], ux = o.vx - o.sx, uy = o.vy - o.sy, ul = Math.hypot(ux, uy), sp = Math.hypot(o.vx, o.vy);
      if (ul > 1e-4) {
        any = true; const du = 3.5 * P.muS * g * dt;
        if (ul <= du) { o.vx -= ux / 3.5; o.vy -= uy / 3.5; o.sx = o.vx; o.sy = o.vy; }
        else { const ax = -P.muS * g * ux / ul, ay = -P.muS * g * uy / ul; o.vx += ax * dt; o.vy += ay * dt; o.sx -= 2.5 * ax * dt; o.sy -= 2.5 * ay * dt; }
      } else if (sp > 0) {
        const dv = P.muR * g * dt;
        if (sp <= dv) { o.vx = o.vy = o.sx = o.sy = 0; } else { any = true; const k = (sp - dv) / sp; o.vx *= k; o.vy *= k; o.sx = o.vx; o.sy = o.vy; }
      }
      if (o.E !== 0) { const de = P.eDecay * dt; o.E = Math.abs(o.E) <= de ? 0 : o.E - Math.sign(o.E) * de; }
      o.x += o.vx * dt; o.y += o.vy * dt;
      if (o.x < R) { o.x = R; cushion(o, i, -1, 0, 'L'); }
      if (o.x > W - R) { o.x = W - R; cushion(o, i, 1, 0, 'R'); }
      if (o.y < R) { o.y = R; cushion(o, i, 0, -1, 'B'); }
      if (o.y > H - R) { o.y = H - R; cushion(o, i, 0, 1, 'T'); }
    }
    for (let i = 0; i < 3; i++) for (let j = i + 1; j < 3; j++) {
      const p = b[i], q = b[j]; let nx = q.x - p.x, ny = q.y - p.y; const d = Math.hypot(nx, ny);
      if (d >= 2 * R || d === 0) continue;
      nx /= d; ny /= d; const rel = (p.vx - q.vx) * nx + (p.vy - q.vy) * ny, ov = 2 * R - d;
      p.x -= nx * ov / 2; p.y -= ny * ov / 2; q.x += nx * ov / 2; q.y += ny * ov / 2;
      if (rel <= 0) continue;
      if (i === 0 && second < 0) {
        const ps = Math.hypot(p.vx, p.vy);
        const e = { k: 'b', ball: j, x: p.x, y: p.y, t, cush };
        if (ps > 0) { const cr = p.vx / ps * ny - p.vy / ps * nx; e.thick = 1 - Math.abs(cr); e.side = Math.sign(cr); }
        if (first < 0) first = j; else if (j !== first) { second = j; if (cush < 3) fail = true; }
        ev.push(e);
      }
      const imp = (1 + P.eBall) / 2 * rel; { const tX = -ny, tY = nx, wt = (p.vx - q.vx) * tX + (p.vy - q.vy) * tY + p.E + q.E, wz = -((p.sx + q.sx) * nx + (p.sy + q.sy) * ny), wl = Math.hypot(wt, wz);
        if (wl > 1e-9) { const jf = Math.min((0.009951 + 0.108 * Math.exp(-1.088 * wl)) * imp, wl / 7), ft = -jf * wt / wl, ds = 2.5 * jf * wz / wl;      // 공끼리 마찰
          p.vx += ft * tX; p.vy += ft * tY; q.vx -= ft * tX; q.vy -= ft * tY; p.E += 2.5 * ft; q.E += 2.5 * ft; p.sx += ds * nx; p.sy += ds * ny; q.sx += ds * nx; q.sy += ds * ny; } }
      p.vx -= imp * nx; p.vy -= imp * ny; q.vx += imp * nx; q.vy += imp * ny; any = true;
    }
    t += dt; step++;
    if (rec && step % rec === 0) snap();
    if (!any) break;
    if (early && (second >= 0 || fail)) break;
  }
  if (rec) snap();
  const ok = second >= 0 && !fail;
  return { ok, ev, frames, dur: t, first, second };
}

// 레일 종류: T·B = 장쿠션(긴 쪽), L·R = 단쿠션
const LONG = s => s === 'T' || s === 'B';
// 길 이름 붙이기 (수구 사건 목록 → 이름·레일 순서·설명)
function classify(res, pos, shot) {
  const ev = res.ev, bi = ev.findIndex(e => e.k === 'b');
  const before = ev.slice(0, Math.max(bi, 0)).filter(e => e.k === 'c');
  const firstHit = ev[bi];
  const second = ev.findIndex((e, i) => i > bi && e.k === 'b' && e.ball !== firstHit.ball);
  const rails = ev.slice(bi + 1, second < 0 ? ev.length : second).filter(e => e.k === 'c');
  const seqAll = ev.slice(0, second < 0 ? ev.length : second).filter(e => e.k === 'c').map(e => LONG(e.side) ? '장' : '단');
  const seq = seqAll.join('→');
  const run = (rails[0] || before[0] || {}).run || 0;
  if (before.length > 0) {
    return { name: before.length >= 2 ? '더블 뱅크샷' : '뱅크샷', alias: '쿠션 먼저 (가라쿠)', seq, run,
      why: `공보다 쿠션을 먼저 ${before.length}번 맞히고 1적구로 갑니다. 적구가 가깝게 붙어 있거나 두께 맞추기가 어려울 때 씁니다.` };
  }
  const r = rails.map(e => LONG(e.side) ? 'L' : 'S');
  const r3 = r.slice(0, 3).join('');
  const shortSides = new Set(rails.filter(e => !LONG(e.side)).map(e => e.side));
  const obj = pos[firstHit.ball], thin = firstHit.thick != null && firstHit.thick <= 0.3;
  if (shortSides.size >= 2 && rails.length >= 4) return { name: '대회전', alias: '테이블 크게 돌기', seq, run, why: '단쿠션 두 곳을 다 거쳐 테이블을 한 바퀴 크게 돕니다. 힘이 넉넉해야 하고, 순회전으로 각을 펴 줍니다.' };
  if (r3.startsWith('LS')) {
    // 앞·뒤 판정: 수구가 적구의 어느 쪽을 맞혔는지(side) × 길이 도는 방향(circ). 연습장 모범 샷으로 맞춤: 같으면 뒤돌리기
    const [a1, b1, c1] = rails.length >= 3 ? rails : [rails[0], rails[1], rails[1]];
    const circ = Math.sign((b1.x - a1.x) * (c1.y - b1.y) - (b1.y - a1.y) * (c1.x - b1.x));
    if (thin) return { name: '빗겨치기', alias: '얇게 맞혀 앞으로', seq, run, why: '1적구를 얇게 스치듯 맞혀 수구가 힘을 거의 잃지 않고 장→단→장을 돕니다. 두께가 얇아 조금만 틀려도 빠지니 겨냥을 정확히.' };
    if ((firstHit.side || 0) * circ > 0) return { name: '뒤돌리기', alias: '우라마시', seq, run, why: '1적구를 맞힌 뒤 수구가 적구 뒤쪽으로 돌아 장→단→장. 순회전이 단쿠션에서 각을 넓혀 2적구 쪽으로 펴 줍니다.' };
    return { name: '앞돌리기', alias: '오마와시', seq, run, why: '수구가 1적구 앞쪽을 지나 반대편 장쿠션부터 장→단→장을 돕니다. 두께로 첫 장쿠션 지점을 정합니다.' };
  }
  if (r3 === 'SLS' || r3.startsWith('SL')) return { name: '옆돌리기', alias: '하코마와시', seq, run, why: '1적구를 맞고 단쿠션부터 단→장→단으로 짧게 돕니다. 공들이 단쿠션 쪽에 모여 있을 때 좋습니다.' };
  if (r3.startsWith('LL')) return { name: '가로지르기', alias: '장–장 더블 레일', seq, run, why: '장쿠션을 두 번 연달아 가로질러 맞습니다. 테이블 폭이 짧아 각이 조금만 틀려도 크게 벗어나니 두께를 정확히.' };
  if (r3.startsWith('SS')) return { name: '단–단 리버스', alias: '단쿠션 두 번', seq, run, why: '단쿠션을 연달아 맞는 길입니다. 역회전이 섞이는 경우가 많아 회전 방향을 잘 보세요.' };
  return { name: '기타 길', alias: seq, seq, run, why: '정해진 이름이 없는 길입니다. 레일 순서를 보고 치세요.' };
}

// 후보 샷 만들기: 1° 간격 전체 + 각 적구를 향한 두께 단위
function candidates(pos, firstPick) {
  const { R } = TABLE, list = [];
  const angs = [];
  for (let a = 0; a < 360; a += 1) angs.push(a * Math.PI / 180);
  for (let j = 1; j < 3; j++) {
    if (firstPick && firstPick !== j) continue;
    const dx = pos[j].x - pos[0].x, dy = pos[j].y - pos[0].y, d = Math.hypot(dx, dy), base = Math.atan2(dy, dx);
    for (let k = -7; k <= 7; k++) { const off = k / 8 * 2 * R; angs.push(base + Math.asin(Math.max(-1, Math.min(1, off / d)))); }
  }
  for (const angle of angs) for (const tipX of [-2.5, -1, 0, 1, 2.5]) for (const tipY of [-1, 1]) for (const power of [4, 6, 8]) list.push({ angle, tipX, tipY, power });
  return list;
}
// 쉬운 정도: 조금 틀려도 득점되는지 (겨냥 ±0.4°·±0.8°, 힘 ±1, 회전 ±1)
function ease(pos, s, dt) {
  const d = Math.PI / 180, var_ = [{ angle: s.angle + 0.4 * d }, { angle: s.angle - 0.4 * d }, { angle: s.angle + 0.8 * d }, { angle: s.angle - 0.8 * d },
    { power: s.power + 1 }, { power: s.power - 1 }, { tipX: s.tipX + 1 }, { tipX: s.tipX - 1 }];
  let n = 0; for (const v of var_) if (simulate(pos, { ...s, ...v }, dt, 0, true).ok) n++;
  return n / var_.length;
}
if (typeof module !== 'undefined') module.exports = { TABLE, PHY, simulate, classify, candidates, ease, speedOf };
