#!/usr/bin/env python3
"""플랜 사용량(5시간·주간 한도)을 상태줄이 받은 값에서 읽어 훅 JSON으로 내보낸다.

무인(non-stop) 작업 중 세션이 스스로 판단하도록, 에이전트가 끝나는 시점과
세션 시작 시점에 현재 한도 사용률을 모델 컨텍스트로 주입한다.

사용:
  usage-guard.py statusline [--quiet]   상태줄 명령. stdin 의 JSON 에서 rate_limits 를 캐시에 적고 한 줄을 출력한다
  usage-guard.py <hookEventName>        훅. 캐시를 읽어 판정을 주입한다(SessionStart · SubagentStop · manual …)
  usage-guard.py diag                   진단. 상태줄이 도는지, 값이 들어오는지를 사람이 읽을 글로 출력한다

데이터 출처: Claude Code 가 상태줄 명령의 stdin 으로 넘기는 `rate_limits`(공식 문서에 있는 필드).
  - five_hour · seven_day · spend_limit — 각각 used_percentage(0~100) 와 resets_at(Unix 초).
  - 구독 로그인일 때만, 세션의 첫 응답 뒤부터 들어온다. 리셋 시각이 지난 창은 빠진다.
  - **모델 한정 주간 한도는 들어오지 않는다** — claude.ai 의 Settings > Usage 에서만 보인다.

훅은 이 값을 직접 받지 못한다(훅 입력에 rate_limits 가 없다). 그래서 상태줄이 받은 값을 파일에 적어 두고
훅이 그 파일을 읽는다. 네트워크 호출은 하지 않는다.

예전 판은 문서화되지 않은 주소(api.anthropic.com/api/oauth/usage)를 세션 토큰으로 직접 불렀다. 없앴다 —
비공식 주소라 언제든 바뀌거나 429 로 막히고, 클라우드 세션에서는 세션 내부 토큰 파일을 읽어야 했다.

주의:
- 어떤 실패에도 세션을 막지 않는다. 항상 exit 0.
- 상태줄이 실행되지 않는 환경(웹 세션에서 그럴 수 있다 — 문서에 명시가 없다)에서는 값이 없다.
  그때는 "조회 불가" 로 알리고 보수적으로 진행하게 한다. `diag` 로 어느 경우인지 가린다.
"""
import json, os, sys, time, datetime, pathlib

# 판정 기준. 실측으로 보정한 값 — 서브에이전트 약 95만 토큰 시점에 주간 한도에 걸렸다.
STOP_AT = 95      # 이 이상이면 신규 에이전트 스폰 중지
SLOW_AT = 85      # 이 이상이면 동시 1개 + 경량 QA
STALE_AFTER = 30 * 60   # 이보다 오래된 값은 실제보다 낮을 수 있다 — 보수적으로 판정한다

WINDOWS = (('five_hour', '5시간'), ('seven_day', '주간(전체)'), ('spend_limit', '지출'))
ASK_HUMAN = ('정확한 수치는 사람이 claude.ai 의 Settings > Usage 에서 본다 — '
             '/usage 는 사람이 입력하는 명령이라 실행하려 하지 말 것.')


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
    # 조회 실패는 조용히 넘긴다. 판단 근거가 없다는 사실과 그때의 행동만 알린다.
    emit({'suppressOutput': True, 'hookSpecificOutput': {
        'hookEventName': event,
        'additionalContext': f'[사용량] 조회 불가({why}) — 한도 수치 없이 진행. '
                             '보수적으로 동시 에이전트 1개로 제한하고, 429·한도 안내가 나오면 즉시 중지·재예약할 것. '
                             + ASK_HUMAN}})


def hook(event):
    now = time.time()
    c = load_cache()
    if c is None:
        if event == 'SessionStart':
            unavailable(event, '세션 시작 — 값은 첫 응답 뒤부터 들어온다. 에이전트를 띄우기 전에 '
                               '`python3 .claude/ops/bin/usage-guard.py manual` 로 다시 볼 것')
        unavailable(event, '상태줄 값 없음 — `python3 .claude/ops/bin/usage-guard.py diag` 로 원인 확인')
    saved, rl = num(c.get('saved_at')), c.get('rate_limits')
    if saved is None or not isinstance(rl, dict):
        unavailable(event, '상태줄은 도는데 rate_limits 가 아직 없음 — 첫 응답 전이거나 구독 로그인이 아님')
    rows = windows(rl, now)
    if not rows:
        unavailable(event, f'받아 둔 값({age_text(now - saved)})의 창이 모두 리셋됨 — 새 값 대기')

    rows.sort(key=lambda r: -r[1])
    age = now - saved
    stale = age >= STALE_AFTER
    summary = ' · '.join(f'{l} {p:.0f}%' for l, p, _ in rows)
    worst_label, worst_pct, worst_reset = rows[0]

    if worst_pct >= STOP_AT:
        verdict = (f'중지 — {worst_label} {worst_pct:.0f}%. 신규 에이전트를 띄우지 말고, '
                   f'진행 중 작업만 마무리(머지 포함)한 뒤 {kst(worst_reset, now)} 이후로 '
                   'send_later 재개 예약하고 대기.')
        notice = f'{worst_label} {worst_pct:.0f}% — 신규 에이전트 중지'
    elif worst_pct >= SLOW_AT:
        verdict = (f'감속 — {worst_label} {worst_pct:.0f}%. 동시 에이전트 1개로 줄이고 '
                   f'QA는 경량(캡처 최소·계측 위주)으로. 리셋 {kst(worst_reset, now)}.')
        notice = f'{worst_label} {worst_pct:.0f}% — 감속 권고'
    elif stale:
        verdict = (f'계속(보수적) — 최고 {worst_label} {worst_pct:.0f}% 였지만 {age_text(age)} 값이라 '
                   '지금은 더 높을 수 있다. 동시 에이전트 1개.')
        notice = None
    else:
        verdict = f'계속 — 여유 있음(최고 {worst_label} {worst_pct:.0f}%). 동시 에이전트 최대 2개.'
        notice = None

    lines = [f'[사용량 · 상태줄 값 · {age_text(age)}] ' + summary,
             '  ' + ' | '.join(f'{l} 리셋 {kst(r, now)}' for l, _, r in rows),
             f'  판정: {verdict}',
             '  모델 한정 주간 한도는 이 값에 없다 — 특정 모델만 한도 안내·429 가 나오면 그 모델을 멈추고 '
             'Opus 였으면 sonnet 으로 내릴 것(Haiku 는 쓰지 않는다 · Fable 은 소유자 요청 때만).']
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
