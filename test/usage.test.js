#!/usr/bin/env node
// usage-guard.py — 상태줄이 받은 rate_limits 를 캐시에 적고, 훅이 그 캐시로 판정하는 흐름을 실제로 돌린다.
// 네트워크를 쓰지 않는다(예전 판의 비공식 주소 호출이 되살아나면 「조회 불가」 시험이 잡는다 — 토큰이 없어도 값이 나와야 한다).
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const { REPO, ok, done, run, tmpdir } = require('./lib');

const SCRIPT = path.join(REPO, 'payload/.claude/ops/bin/usage-guard.py');
const dir = tmpdir('usage');
const cache = path.join(dir, 'cache.json');
const env = { CLAUDE_OPS_USAGE_CACHE: cache, HOME: dir, CLAUDE_CONFIG_DIR: path.join(dir, 'cfg') };
const now = Math.floor(Date.now() / 1000);

const py = (args, input) => run('python3', [SCRIPT, ...args], { env, input: input === undefined ? '' : input });
const status = (obj, ...flags) => py(['statusline', ...flags], JSON.stringify(obj));
const hook = (event) => {
  const r = py([event]);
  let j = null; try { j = JSON.parse(r.stdout); } catch (_) { /* 아래에서 실패로 드러난다 */ }
  return { r, j, ctx: j && j.hookSpecificOutput ? j.hookSpecificOutput.additionalContext : '' };
};
const limits = (five, seven, extra = {}) => ({
  model: { display_name: 'Opus 5.5' }, version: '9.9.9',
  rate_limits: {
    five_hour: { used_percentage: five, resets_at: now + 3600 },
    seven_day: { used_percentage: seven, resets_at: now + 86400 },
    ...extra,
  },
});
const reset = () => { try { fs.rmSync(cache); } catch (_) { /* 없으면 그만 */ } };

// ── 값이 없을 때 ───────────────────────────────────────────────────────
{
  let h = hook('SubagentStop');
  ok(h.r.code === 0 && /값 없음/.test(h.ctx) && /Settings > Usage/.test(h.ctx), '캐시 없음 → 값 없음 + Settings > Usage 안내', h.r.out);
  ok(!/동시 에이전트/.test(h.ctx), '값이 없어도 에이전트 수를 정하지 않는다');
  ok(h.j.hookSpecificOutput.hookEventName === 'SubagentStop', '훅 이벤트 이름을 그대로 돌려준다');
  h = hook('SessionStart');
  ok(h.r.code === 0 && h.j && !h.j.hookSpecificOutput, 'SessionStart 에 값 없음 → 아무것도 주입하지 않는다', h.r.out);

  const d = py(['diag']);
  ok(d.code === 0 && /한 번도 실행되지 않았다/.test(d.out), 'diag: 캐시 없음 → 상태줄이 실행되지 않았다', d.out);
}

// ── 상태줄은 도는데 rate_limits 가 없을 때(첫 응답 전) ─────────────────
{
  const s = status({ model: { display_name: 'Opus 5.5' }, version: '9.9.9' });
  ok(s.code === 0 && s.stdout.trim() === 'Opus 5.5', '값 없는 상태줄 → 모델 이름만 출력', s.out);
  ok(fs.existsSync(cache), '값이 없어도 상태줄이 돌았다는 사실은 남긴다');
  const h = hook('SubagentStop');
  ok(/값 없음/.test(h.ctx) && /rate_limits 가 아직 없음/.test(h.ctx), '값 없는 캐시 → 값 없음(원인을 구분한다)', h.ctx);
  const d = py(['diag']);
  ok(/rate_limits 가 한 번도 들어오지 않았다/.test(d.out), 'diag: 상태줄은 도는데 값이 없다', d.out);
}

// ── 판정 ───────────────────────────────────────────────────────────────
{
  const s = status(limits(42, 61));
  ok(s.stdout.trim() === 'Opus 5.5 · 5h 42% · 7d 61%', '상태줄 한 줄 — 모델 · 5h · 7d', s.out);
  let h = hook('SubagentStop');
  ok(/주간\(전체\) 61% · 5시간 42%/.test(h.ctx) && !/권고|임박/.test(h.ctx), '85% 미만 → 값만 알린다', h.ctx);
  ok(!h.j.systemMessage, '여유가 있을 때는 사람에게 알림을 띄우지 않는다');
  ok(!/동시 에이전트|경량/.test(h.ctx), '에이전트 수나 검증 강도를 정하지 않는다');

  status(limits(88, 61));
  h = hook('SubagentStop');
  ok(/한도 임박 — 5시간 88%/.test(h.ctx) && /한도 임박/.test(h.j.systemMessage || ''), '85% 이상 → 한도 임박', h.ctx);

  status(limits(40, 96));
  h = hook('SubagentStop');
  ok(/중지 권고 — 주간\(전체\) 96%/.test(h.ctx) && /리셋은/.test(h.ctx), '95% 이상 → 중지 권고 + 리셋 시각', h.ctx);

  status(limits(10, 20, { spend_limit: { used_percentage: 97, resets_at: now + 600, period: 'monthly' } }));
  h = hook('manual');
  ok(/중지 권고 — 지출 97%/.test(h.ctx), '지출 한도도 판정에 들어간다', h.ctx);

  ok(py(['manual', '--force']).code === 0 && /중지/.test(py(['manual', '--force']).stdout), '예전 인자 --force 를 받아도 그대로 동작한다');
}

// ── 값이 없는 입력이 받아 둔 값을 덮지 않는다 ─────────────────────────
{
  reset();
  status(limits(50, 60));
  status({ model: { display_name: 'Opus 5.5' } });
  const h = hook('SubagentStop');
  ok(/주간\(전체\) 60%/.test(h.ctx), '뒤에 온 빈 입력이 캐시를 지우지 않는다', h.ctx);
}

// ── 5시간 창이 없는 플랜 ──────────────────────────────────────────────
{
  reset();
  const s = status({ model: { display_name: 'Opus 5.5' }, rate_limits: { seven_day: { used_percentage: 37, resets_at: now + 86400 } } });
  ok(s.stdout.trim() === 'Opus 5.5 · 7d 37%', '5시간 창이 없으면 상태줄은 주간만 보여 준다', s.out);
  const h = hook('SubagentStop');
  ok(/주간\(전체\) 37%/.test(h.ctx) && !/5시간/.test(h.ctx) && !/값 없음/.test(h.ctx), '5시간 창이 없어도 주간 값으로 알린다', h.ctx);
}

// ── 리셋 시각이 지난 창 ───────────────────────────────────────────────
{
  reset();
  status({ rate_limits: { five_hour: { used_percentage: 99, resets_at: now - 10 }, seven_day: { used_percentage: 30, resets_at: now + 86400 } } });
  let h = hook('SubagentStop');
  ok(/주간\(전체\) 30%/.test(h.ctx) && !/99%/.test(h.ctx) && !/권고/.test(h.ctx), '리셋이 지난 창(99%)은 판정에서 뺀다', h.ctx);

  status({ rate_limits: { five_hour: { used_percentage: 99, resets_at: now - 10 } } });
  h = hook('SubagentStop');
  ok(/값 없음/.test(h.ctx) && /모두 리셋됨/.test(h.ctx), '남은 창이 없으면 값 없음', h.ctx);
}

// ── 오래된 값 ─────────────────────────────────────────────────────────
{
  reset();
  status(limits(40, 50));
  const c = JSON.parse(fs.readFileSync(cache, 'utf8'));
  c.saved_at = now - 45 * 60;
  fs.writeFileSync(cache, JSON.stringify(c));
  let h = hook('SubagentStop');
  ok(/45분 전/.test(h.ctx) && /오래된 값/.test(h.ctx), '30분 넘은 값 → 오래됐다고 덧붙인다', h.ctx);

  c.rate_limits.seven_day.used_percentage = 90;
  fs.writeFileSync(cache, JSON.stringify(c));
  h = hook('SubagentStop');
  ok(/한도 임박 — 주간\(전체\) 90%/.test(h.ctx) && /오래된 값/.test(h.ctx), '오래된 값이어도 문턱을 넘었으면 한도 임박을 알린다', h.ctx);
}

// ── 깨진 입력 · 깨진 캐시에도 세션을 막지 않는다 ─────────────────────
{
  reset();
  let s = py(['statusline'], '{ 깨진 json');
  ok(s.code === 0, '깨진 상태줄 입력 → exit 0', s.out);
  s = status(limits(1, 2), '--quiet');
  ok(s.code === 0 && s.stdout === '', '--quiet → 출력 없이 캐시만 적는다(자기 상태줄에 끼워 쓸 때)', s.out);
  ok(/주간\(전체\) 2%/.test(hook('SubagentStop').ctx), '--quiet 로 적은 값도 훅이 읽는다');

  fs.writeFileSync(cache, '쓰레기');
  const h = hook('SubagentStop');
  ok(h.r.code === 0 && /값 없음/.test(h.ctx), '깨진 캐시 → 값 없음(exit 0)', h.r.out);
  ok(status(limits(5, 6)).code === 0 && /주간\(전체\) 6%/.test(hook('SubagentStop').ctx), '깨진 캐시 위에 다시 적는다');
}

// ── 네트워크·토큰을 쓰지 않는다 ───────────────────────────────────────
{
  const src = fs.readFileSync(SCRIPT, 'utf8');
  ok(!/subprocess|urllib|http\.client|requests|curl/.test(src.replace(/"""[\s\S]*?"""/, '')), '코드에 네트워크 호출이 없다');
  ok(!/INGRESS_TOKEN|credentials\.json|accessToken/.test(src), '세션 토큰·자격 증명 파일을 읽지 않는다');
}

// ── base 설정이 이 스크립트를 상태줄과 훅으로 건다 ────────────────────
{
  const base = JSON.parse(fs.readFileSync(path.join(REPO, 'payload/.claude/ops/settings.base.json'), 'utf8'));
  ok(base.statusLine && base.statusLine.type === 'command' && /usage-guard\.py" statusline$/.test(base.statusLine.command), 'settings.base.json 에 statusLine 이 있다');
  ok(/usage-guard/.test(base.hooks.SessionStart[0].hooks[0].command) && /usage-guard/.test(base.hooks.SubagentStop[0].hooks[0].command), '훅 둘은 그대로 있다');
}

done(__filename);
