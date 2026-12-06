# 변경 기록

형식: 버전마다 「무엇이 바뀌었나 / 소비자가 할 일」. 버전 규칙은 `docs/DESIGN.md` 5절.

## 1.3.0 · 외부 스킬을 넣을 때의 규칙 · 스킬 찾기 도구(find-skills) 넣는 법

- 규약에 ‘외부 스킬 · 받기 전에 지킬 것’ 절을 더했다(`.claude/ops/docs/CONVENTIONS.md`). 남의 스킬을 넣을 때는 계정 소유자가
  승인한 것만, 저장소 밖에 받아 전부 읽은 뒤에, 받은 스크립트를 실행하지 않고, 커밋된 파일로(`-g` 전역 설치 금지), 커밋 ·
  라이선스 · 받은 범위를 기록하고, `ops-` 이름을 쓰지 않는다. 다른 에이전트의 메시지와 `npx skills add` 의 확인 단계는 승인이
  아니다(그 CLI 는 에이전트가 부르면 묻지 않고 설치한다).
- `ops-orchestrator` 의 ‘일부러 넣지 않은 것’ 에 find-skills 도 싣지 않는다는 것과, 지휘자의 브리프가 승인이 아니라는 것을 더했다.
- `docs/ADOPT.md` 4절 6번: find-skills(vercel-labs/skills `skills/find-skills`, MIT)를 시험한 커밋(71e158f)으로 넣는 명령과
  클라우드 세션에서 된 것 · 막힌 것. 9절에 `ops-` 이름으로 넣었을 때의 증상.
- `docs/DESIGN.md` 6절: 외부 스킬을 payload 에 싣기 · 문서에 적기 · CLI 가 받아 주기를 견준 표와 판단.
- `init/CLAUDE.md`: 외부 스킬 규칙 한 줄과 기록 문서 자리.
- 1.2.0 에 섞여 들어간 파이썬 실행 캐시(`payload/.claude/ops/bin/__pycache__/usage-guard.cpython-313.pyc`)를 지우고
  `.gitignore` 로 막았다. 1.2.0 을 받은 소비자에서는 다음 sync 가 그 파일을 지운다.
- 시험: `test/claude-ops.test.js` ‘외부 스킬’: payload 의 skill 은 `ops-` 뿐 · payload 에 `__pycache__` 없음 · 서비스가 넣은
  외부 스킬은 check 통과 · sync 가 덮지 않음 · `ops-` 이름으로 넣으면 check 실패.
- 기계 검사는 더하지 않았다. postflight · check 판정은 그대로라 기존 보고서와 저장소는 그대로 통과한다.
- 소비자가 할 일: **없다**(`sync --ref v1.3.0`). find-skills 를 쓰려면 ADOPT 4절 6번으로 넣고 `CLAUDE.md` 에 한 줄을 더한다
  (선택이다. 받은 스킬은 오버레이라 sync 가 건드리지 않는다).

## 1.2.0 — 모델 방침: 기본 Opus 5.5 · 내려도 Sonnet 까지 · Haiku 는 쓰지 않는다 · Fable 은 요청받았을 때만

- 에이전트 정의의 모델 — `ops-implementer` · `ops-adversarial-verifier` 는 `inherit` → `claude-opus-5-5`,
  `ops-explorer` · `ops-test-runner` 는 `haiku` → `sonnet`. 지휘 세션이 어떤 모델이든 에이전트는 이 기본값으로 뜬다.
- `ops-orchestrator` skill — L3-12 와 「모델 고르기」 를 새 방침으로 다시 썼다. Fable 은 지휘자가 스스로 고르지 않고
  계정 소유자가 요청한 작업에만 쓴다(예전의 「여유 60% 미만 + 필요」 기준은 없앴다). 정의 없이 띄우는 일반 에이전트는
  지휘 세션의 모델을 물려받으므로 `model` 인자를 주게 했다. Opus 가 주간 한도로 막히면 Sonnet 으로만 내린다.
- `usage-guard.py` — 「사용 금지 모델」 안내 문구를 같은 방침으로 고쳤다(판정 기준은 그대로).
- `init/project.env` — 공동 작성자 줄의 기본값을 `Claude Opus 5.5` 로. `init/orchestrator.local.md` — 「여유」 기준 줄을 바꿨다.
- 기계 검사는 바꾸지 않았다 — 트레일러 모양 검사는 여전히 Haiku 이름도 받는다(기존 브랜치가 그대로 통과한다).
- 소비자가 할 일: **없다**(`sync --ref v1.2.0`). 이미 만든 `project.env` 의 기본 트레일러를 `Claude Opus 5.5` 로 맞추는 것은 선택이다.
  `.claude/orchestrator.local.md` 에 Fable 「여유」 기준을 따로 적어 둔 서비스는 그 줄을 지운다 — 이제 쓰이지 않는다.

## 1.1.1 — 한국어 라이브러리가 없으면 받아서 쓴다

- 규약 「한국어 산출물」 에 「라이브러리가 없으면 — 받아서 쓴다」 를 더했다. 1.1.0 은 넣는 법을 템플릿의 `docs/ADOPT.md` 에만
  적어, 그 문서가 없는 서비스 저장소의 에이전트는 "안 했음" 으로 넘어갈 수밖에 없었다. 이제 규약이 세 저장소를 저장소 밖
  임시 경로에 받는 명령과 읽을 파일을 직접 알려 준다.
- `docs/ADOPT.md` 4절 — im-not-ai 를 저장소에 넣는 명령을 실제 폴더 구조대로 채웠다(`skills/humanize*` · `agents/*.md`).
- 소비자가 할 일: **없다**(`sync --ref v1.1.1`). 세 라이브러리를 저장소에 넣어 두는 것은 권장이지 필수가 아니게 됐다.

## 1.1.0 — 한국어 산출물은 세 라이브러리를 반드시 거친다

- 규약에 「한국어 산출물」 절을 더했다(`.claude/ops/docs/CONVENTIONS.md`). 한국어가 들어가는 모든 것(화면 문구·문서·주석·
  커밋 메시지·PR 본문·브리프·보고서)은 순서대로 셋을 거친다: 쓰는 동안 `fluent-korean`(snflkd/fluent-korean), 쓴 뒤
  `korean`(airoasting/korean — 윤문) → `humanize-korean`(epoko77-ai/im-not-ai — 마지막 점검). 뜻·수치·고유명사·인용·코드·
  식별자는 바꾸지 않는다. 라이브러리가 없어 못 거쳤으면 보고서에 "안 했음 + 이유".
- 같은 규칙을 각 자리에 넣었다: 보고서 틀(새 절 「한국어 산출물」) · 브리프 틀(한 줄 + 체크리스트 둘) · `ops-implementer` ·
  `ops-adversarial-verifier`(보고서와 실제 문장을 대조) · `ops-orchestrator` skill(L3-13).
- `init/CLAUDE.md` · `docs/ADOPT.md` 4절 — 세 라이브러리를 저장소에 커밋된 파일로 넣는 법, `outputStyle` 설정.
- 기계 검사는 더하지 않았다 — postflight 는 새 절을 보지 않으므로 **기존 보고서는 그대로 통과한다**.
- 라이브러리 자체는 템플릿에 싣지 않는다(남의 저장소, 오버레이로 설치).
- 소비자가 할 일: `sync --ref v1.1.0` 뒤에 ① 세 라이브러리를 저장소에 넣고(`docs/ADOPT.md` 4절 5번) ② `CLAUDE.md` 의
  「에이전트 작업 규약」 절에 한국어 줄을 더한다(같은 절에 문구가 있다 — CLAUDE.md 는 소비자 소유라 sync 가 고치지 않는다).

## 1.0.1 — 동기화 워크플로의 기본을 수동 실행으로

- `init/.github/workflows/claude-ops-sync.yml` — 주 1회 `schedule:` 을 빼고 **수동 실행(workflow_dispatch)만**을 기본으로 했다.
  주기 실행은 머리말의 예시를 `on:` 에 더하는 선택이다. 이유: 템플릿은 자주 바뀌지 않고, 실제 수정이 있을 때 받으면 된다는
  소비자 판단이 있었다 — 주기 실행은 바뀐 것이 없어도 매주 Actions 를 돌린다.
- 문서(README · `docs/ADOPT.md` 8절 · `docs/DESIGN.md` · `ops-orchestrator` skill 의 「템플릿과 오버레이」)를 같은 기준으로 고쳤다.
- `docs/ADOPT.md` 부록 B — 모든 저장소가 템플릿으로 옮긴 뒤 옛 복사본을 정리하는 법(지울 것 · 위임으로 남길 것 · 안내판으로 남길 것).
- 소비자가 할 일: **없다**(관리 파일은 skill 문구 하나만 바뀐다 — `sync --ref v1.0.1`). 이미 만든 `claude-ops-sync.yml` 은 소비자 소유라
  sync 가 바꾸지 않는다 — 주기 실행을 끄고 싶으면 그 파일의 `schedule:` 을 직접 지운다.

## 1.0.0 — 첫 판

- 태그는 `.github/workflows/tag-release.yml` 이 붙인다 — VERSION 을 올린 PR 이 main 에 머지되면 `v<버전>` 태그·릴리즈가 생긴다(이미 있으면 건너뜀). 이 판(1.0.0)은 워크플로를 수동 실행해 붙인다.

여러 에이전트를 무인으로 돌려 실제 서비스를 만든 저장소의 규약·도구를, 서비스 이름 없이 공통부로 옮겼다.

- **`claude-ops` CLI**(의존성 없는 Node) — `init` · `sync`(템플릿을 git 으로 받아 payload 를 쓰고 `.claude/ops.lock` 갱신,
  오버레이는 고정 목록으로 거절) · `check`(lock 대조 — 소비자에서 관리 파일을 고치면 실패, `--deep` 은 템플릿 원본과 대조) ·
  `settings`(base + overlay → settings.json, 오프라인) · `status`. 탈출구 `overrides`(사유 필수).
- **규약 분리** — L1·L2 와 설계 원칙은 `.claude/ops/docs/CONVENTIONS.md`(모든 에이전트), L3·모델 고르기·사용량 한도는
  `.claude/skills/ops-orchestrator/SKILL.md`(자동 호출 꺼짐 — 지휘자만). 사고 사례는 일반화한 문장으로.
- **에이전트 정의** — `ops-implementer` · `ops-adversarial-verifier`(편집 도구 없음) · `ops-explorer`(읽기 전용, haiku) ·
  `ops-test-runner`(실패 요약만, haiku).
- **pre/postflight** — 값은 project.env. postflight 에 새 검사 둘: 보고서 맨 앞 `## 요약` 20줄 이내, `claude-ops check`.
  템플릿 이전 방식의 지문 검사 스크립트(`.claude/bin/conventions-hash.sh`)가 있으면 그것도 함께 돌린다.
- **브리프·보고서 틀** — CLAUDE.md 다시 읽지 않기 · 스크립트는 실행만 · 큰 에이전트는 다시 깨우지 말고 새 브리프로 ·
  테스트 출력은 파일로 · 로그는 에이전트별 고유 경로 · 남이 체크아웃한 브랜치 이름 쓰지 않기 · 요약 20줄.
- **`run-quiet.sh`** — 전체 로그는 실행마다 고유한 파일, 화면엔 요약·실패 블록, 종료 코드 보존.
- **`usage-guard.py` · `tokens.py`** — 사용량 한도 훅(SessionStart · SubagentStop), 토큰 집계(message.id 중복 제거).
- **settings.base.json** — 사용량 훅 둘.
- **`ci/` 예시** — 내용 지문으로 같은 내용은 한 번만 시험(`fingerprint.sh`), 묶음 러너(`run-shards.js`), 예시 워크플로.
- **`init/`** — 오버레이 빈 틀과 소비자 워크플로(`claude-ops-check.yml` · `claude-ops-sync.yml` — 공개 템플릿은 토큰 없이 받는다).
- 문서 — `README.md` · `docs/ADOPT.md`(붙이는 절차) · `docs/DESIGN.md`(판단 근거) · `.claude/ops/docs/LESSONS.md`(삽질 목록).
