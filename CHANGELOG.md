# 변경 기록

형식: 버전마다 「무엇이 바뀌었나 / 소비자가 할 일」. 버전 규칙은 `docs/DESIGN.md` 5절.

## 1.3.0 — 사용량 조회를 상태줄의 `rate_limits` 로 (비공식 주소 호출을 없앴다)

- `usage-guard.py` — 문서화되지 않은 주소(`api.anthropic.com/api/oauth/usage`)를 세션 토큰으로 부르던 조회를 없앴다.
  이제 Claude Code 가 상태줄 명령에 넘기는 `rate_limits`(문서에 있는 필드)를 캐시에 적고, 훅이 그 캐시를 읽는다.
  네트워크 호출도, 토큰·자격 증명 파일 읽기도 없다. 새 모드 둘: `statusline`(상태줄 명령) · `diag`(값이 안 나올 때 원인 구분).
- `settings.base.json` — `statusLine` 을 더했다(60초마다 새로 고침). 훅 둘(SessionStart · SubagentStop)은 그대로이고 `--force` 는 뺐다.
- 판정 — 계속 · 감속 · 중지의 문턱(85% · 95%)은 그대로. 값이 30분 넘게 묵었으면 「계속(보수적)」 으로 동시 1개.
  값이 없으면 「조회 불가」 — 동시 1개로 진행하고 사람이 claude.ai 의 Settings > Usage 를 보게 한다.
- **잃은 것**: 모델 한정 주간 한도(「사용 금지 모델」 판정). 상태줄 값에는 5시간 · 주간 전체 · 지출만 들어온다.
  그 값에 기대던 **한도별 모델 지정 규약도 없앴다** — 「Opus 가 막히면 Sonnet 으로 내린다」 같은 규칙은 이제 없다.
  모델 방침(기본 Opus 5.5 · 내려도 Sonnet 까지 · Fable 은 요청받았을 때만)은 그대로다.
- **확인하지 못한 것**: 웹(클라우드) 세션이 상태줄을 실행하는지는 문서에 명시가 없다. 실행하지 않는 환경에서는 매 세션
  「조회 불가」 가 된다 — 서비스 저장소에서 `usage-guard.py diag` 로 한 번 확인한다.
- `README.md` — 한국어 세 라이브러리를 거쳐 다시 썼다(축약체와 em dash 를 없애고 완결된 문장으로). 내용은 1.3.0 기준으로 맞췄다.
- `test/usage.test.js` — 상태줄 → 캐시 → 훅 판정을 실제로 돌린다(값 없음 · 리셋 지난 창 · 오래된 값 · 깨진 입력).
- 소비자가 할 일: `sync --ref v1.3.0`(sync 가 `settings.json` 을 다시 만든다). 저장소 설정의 `statusLine` 은 개인 설정보다
  우선하므로 **로컬에서 쓰던 개인 상태줄이 템플릿 것으로 바뀐다** — 자기 것을 쓰려면 `docs/ADOPT.md` 9절.
  overlay 에 이미 `statusLine` 이 있는 서비스는 그것이 이기므로, 그 스크립트에서 `usage-guard.py statusline --quiet` 를 불러야 값이 쌓인다.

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
