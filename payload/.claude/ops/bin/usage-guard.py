#!/usr/bin/env python3
"""플랜 사용량(주간 한도 등)을 상태줄이 받은 값에서 읽어 훅 JSON으로 내보낸다.

무인(non-stop) 작업 중 세션이 스스로 판단하도록, 에이전트가 끝나는 시점과
세션 시작 시점에 현재 한도 사용률을 모델 컨텍스트로 주입한다.

사용:
  usage-guard.py statusline [--quiet]   상태줄 명령. stdin 의 JSON 에서 rate_limits 를 캐시에 적고 한 줄을 출력한다
  usage-guard.py <hookEventName>        훅. 캐시를 읽어 판정을 주입한다(SessionStart · SubagentStop · manual …)
  usage-guard.py diag                   진단. 상태줄이 도는지, 값이 들어오는지를 사람이 읽을 글로 출력한다

데이터 출처: Claude Code 가 상태줄 명령의 stdin 으로 넘기는 `rate_limits`(공식 문서에 있는 필드).
  - five_hour · seven_day · spend_limit — 각각 used_percentage(0~100) 와 resets_at(Unix 초).
  - 구독 로그인일 때만, 세션의 첫 응답 뒤부터 들어온다. 리셋 시각이 지난 창은 빠진다.
  - 어떤 창이 있는지는 플랜마다 다르다(5시간 창이 없는 플랜도 있다). 들어온 창만 보여 준다.
  - **모델 한정 주간 한도는 들어오지 않는다** — claude.ai 의 Settings > Usage 에서만 보인다.

훅은 이 값을 직접 받지 못한다(훅 입력에 rate_limits 가 없다). 그래서 상태줄이 받은 값을 파일에 적어 두고
훅이 그 파일을 읽는다. 네트워크 호출은 하지 않는다.

예전 판은 문서화되지 않은 주소(api.anthropic.com/api/oauth/usage)를 세션 토큰으로 직접 불렀다. 없앴다 —
비공식 주소라 언제든 바뀌거나 429 로 막히고, 클라우드 세션에서는 세션 내부 토큰 파일을 읽어야 했다.

주의:
- 어떤 실패에도 세션을 막지 않는다. 항상 exit 0.
- 상태줄이 실행되지 않는 환경(웹 세션에서 그럴 수 있다 — 문서에 명시가 없다)에서는 값이 없다.
  그때는 값이 없다는 사실만 알린다. `diag` 로 어느 경우인지 가린다.
- 값과 최소한의 판정(한도 임박 · 중지 권고)만 알린다. 에이전트를 몇 개 띄울지는 정하지 않는다.
"""
import json, os, sys, time, datetime, pathlib

STOP_AT = 95      # 이 이상이면 중지를 권한다
WARN_AT = 85      # 이 이상이면 한도 임박을 알린다
STALE_AFTER = 30 * 60   # 이보다 오래된 값은 실제보다 낮을 수 있다고 덧붙인다

WINDOWS = (('five_hour', '5시간'), ('seven_day', '주간(전체)'), ('spend_limit', '지출'))
ASK_HUMAN = '정확한 수치는 사람이 claude.ai 의 Settings > Usage 에서 본다(/usage 는 사람이 입력하는 명령이다).'


def cache_path():
    p = os.environ.get('CLAUDE_OPS_USAGE_CACHE')
    if p:
        return pathlib.Path(p)
    base = os.environ.get('CLAUDE_CONFIG_DIR') or (pathlib.Path.home() / '.claude')
    return pathlib.Path(base) / 'ops-usage-cache.json'    # 저장소 밖 — 커밋에 섞이지 않는다


def load_cache():
    try:
        d = json.loads(cache_path().read_text())
        return d if isinstance(d, dict) else None
    except Exception:
        return None


def save_cache(d):
    p = cache_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + f'.{os.getpid()}.tmp')
    tmp.write_text(json.dumps(d, ensure_ascii=False))
    os.replace(tmp, p)   # 여러 세션이 같은 파일을 써도 반쯤 쓰인 파일이 보이지 않게


def num(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def windows(rate_limits, now):
    """[(라벨, 퍼센트, 리셋(Unix 초) or None)] — 리셋 시각이 지난 창은 뺀다."""
    rows = []
    if not isinstance(rate_limits, dict):
        return rows
    for key, label in WINDOWS:
        w = rate_limits.get(key)
        if not isinstance(w, dict):
            continue
        pct, reset = num(w.get('used_percentage')), num(w.get('resets_at'))
        if pct is None or (reset is not None and reset <= now):
            continue
        rows.append((label, pct, reset))
    return rows


def kst(epoch, now):
    if not epoch:
        return '-'
    t = datetime.datetime.fromtimestamp(epoch, datetime.timezone(datetime.timedelta(hours=9)))
    mins = max(0, int((epoch - now) // 60))
    return f"{t:%m-%d %H:%M}KST/{mins // 60}h{mins % 60:02d}m"


def age_text(sec):
    m = int(max(0, sec) // 60)
    return '방금' if m < 1 else (f'{m}분 전' if m < 120 else f'{m // 60}시간 전')


# ── 상태줄 ─────────────────────────────────────────────────────────────

def statusline():
    try:
        data = json.loads(sys.stdin.read() or '{}')
    except Exception:
        data = {}
    if not isinstance(data, dict):
        data = {}
    now = time.time()
    rl = data.get('rate_limits')
    model = (data.get('model') or {}).get('display_name') if isinstance(data.get('model'), dict) else None

    cache = load_cache() or {}
    cache['seen_at'] = now                     # 값이 없어도 "상태줄이 돌았다" 는 사실은 남긴다(diag 가 본다)
    cache['version'] = data.get('version')
    if isinstance(rl, dict) and rl:            # 값이 들어온 때만 갱신 — 첫 응답 전의 빈 입력이 덮지 않게
        cache['rate_limits'] = rl
        cache['saved_at'] = now
    try:
        save_cache(cache)
    except Exception:
        pass

    if '--quiet' in sys.argv:
        return
    short = {'5시간': '5h', '주간(전체)': '7d', '지출': '지출'}
    parts = [model] if model else []
    parts += [f'{short[l]} {p:.0f}%' for l, p, _ in windows(rl, now)]
    print(' · '.join(parts))


# ── 진단 ───────────────────────────────────────────────────────────────

def diag():
    now = time.time()
    c = load_cache()
    print(f'캐시 파일: {cache_path()}')
    if c is None:
        print('결과: 캐시가 없다 — 이 환경에서 상태줄 명령이 한 번도 실행되지 않았다.')
        print('  · .claude/settings.json 에 statusLine 이 있는지(`claude-ops settings` 로 다시 만든다) 확인한다.')
        print('  · 설정은 세션을 열 때 읽힌다 — 고쳤으면 새 세션에서 다시 본다.')
        print('  · 웹(클라우드) 세션은 상태줄을 실행하지 않을 수 있다. 그 경우 세션 안 자동 조회는 불가능하다.')
        print('  · ' + ASK_HUMAN)
        return
    seen = num(c.get('seen_at'))
    if seen is not None:
        print(f'상태줄 마지막 실행: {age_text(now - seen)} (Claude Code {c.get("version") or "?"})')
    saved, rl = num(c.get('saved_at')), c.get('rate_limits')
    if saved is None or not isinstance(rl, dict):
        print('결과: 상태줄은 도는데 rate_limits 가 한 번도 들어오지 않았다.')
        print('  · 세션의 첫 응답 전이면 정상이다 — 메시지를 한 번 보낸 뒤 다시 본다.')
        print('  · 계속 없으면 구독 로그인이 아니거나(API 키 인증) 이 환경이 값을 넘기지 않는다.')
        print('  · ' + ASK_HUMAN)
        return
    rows = windows(rl, now)
    print(f'rate_limits 마지막 수신: {age_text(now - saved)}')
    if not rows:
        print('결과: 값은 받았지만 모든 창의 리셋 시각이 지났다 — 다음 응답 뒤에 새 값이 들어온다.')
        return
    for l, p, r in rows:
        print(f'  {l} {p:.0f}% · 리셋 {kst(r, now)}')
    print('결과: 자동 조회가 된다. 모델 한정 주간 한도는 이 값에 없다 — Settings > Usage 에서만 보인다.')


# ── 훅 ─────────────────────────────────────────────────────────────────

def emit(payload):
    print(json.dumps(payload, ensure_ascii=False))
    sys.exit(0)


def unavailable(event, why):
    # 값이 없다는 사실만 알린다. 어떻게 진행할지는 정하지 않는다.
    if event == 'SessionStart':
        emit({'suppressOutput': True})   # 새 세션에는 값이 없는 것이 정상이다 — 알릴 것이 없다
    emit({'suppressOutput': True, 'hookSpecificOutput': {
        'hookEventName': event,
        'additionalContext': f'[사용량] 값 없음({why}). ' + ASK_HUMAN}})


def hook(event):
    now = time.time()
    c = load_cache()
    if c is None:
        unavailable(event, '상태줄이 실행된 적 없음 — `python3 .claude/ops/bin/usage-guard.py diag` 로 원인 확인')
    saved, rl = num(c.get('saved_at')), c.get('rate_limits')
    if saved is None or not isinstance(rl, dict):
        unavailable(event, '상태줄은 도는데 rate_limits 가 아직 없음 — 첫 응답 전이거나 구독 로그인이 아님')
    rows = windows(rl, now)
    if not rows:
        unavailable(event, f'받아 둔 값({age_text(now - saved)})의 창이 모두 리셋됨')

    rows.sort(key=lambda r: -r[1])
    age = now - saved
    worst_label, worst_pct, worst_reset = rows[0]
    lines = [f'[사용량 · {age_text(age)} 값] ' + ' · '.join(f'{l} {p:.0f}%' for l, p, _ in rows),
             '  ' + ' | '.join(f'{l} 리셋 {kst(r, now)}' for l, _, r in rows)]

    notice = None
    if worst_pct >= STOP_AT:
        lines.append(f'  중지 권고 — {worst_label} {worst_pct:.0f}%. 새 에이전트를 띄우면 작업 도중에 한도에 걸릴 수 있다. '
                     f'리셋은 {kst(worst_reset, now)}.')
        notice = f'{worst_label} {worst_pct:.0f}% — 중지 권고'
    elif worst_pct >= WARN_AT:
        lines.append(f'  한도 임박 — {worst_label} {worst_pct:.0f}%. 리셋은 {kst(worst_reset, now)}.')
        notice = f'{worst_label} {worst_pct:.0f}% — 한도 임박'
    if age >= STALE_AFTER:
        lines.append('  오래된 값이다 — 지금은 더 높을 수 있다.')

    payload = {'suppressOutput': True, 'hookSpecificOutput': {
        'hookEventName': event, 'additionalContext': '\n'.join(lines)}}
    if notice:
        payload['systemMessage'] = '사용량 ' + notice
    emit(payload)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]   # --force 는 예전 판의 인자 — 받되 쓰지 않는다
    mode = args[0] if args else 'SessionStart'
    if mode == 'statusline':
        statusline()
    elif mode == 'diag':
        diag()
    else:
        hook(mode)


if __name__ == '__main__':
    try:
        main()
    except SystemExit:
        raise
    except Exception:
        sys.exit(0)   # 훅·상태줄이 세션을 막지 않는다
