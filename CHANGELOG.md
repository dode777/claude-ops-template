# 변경 기록

형식: 버전마다 「무엇이 바뀌었나 / 소비자가 할 일」. 버전 규칙은 `docs/DESIGN.md` 5절.

## 2.2.0 — 규약을 주제별 문서로 나누고 UI 주제를 더했다

- 규약 문서를 주제별로 나눴다. `CONVENTIONS.md` 는 작업 규약(L1, L2)만 담고 맨 앞에 주제 표를 둔다. 한국어 규칙은 내용을 바꾸지 않고 `KOREAN.md` 로 옮겼다.
- `UI.md` 를 더했다. 화면을 직접 만들기 전에 먼저 찾는다는 원칙과 찾을 곳을 적었다.
  - AI 기능 화면(Thinking, 스트리밍 텍스트, 승인 카드)은 beautifului.dev, 일반 컴포넌트는 21st.dev 에서 `npx shadcn` 으로 가져온다.
  - 감각은 skill 로 입힌다. Taste Skill, UI Skills, Emil Design Engineering 의 설치 명령을 적었다.
  - 저장소 루트의 `DESIGN.md` 에 규칙을 적어 두고 화면마다 그 값을 쓴다.
- 코드 스타일은 템플릿이 정하지 않는다. 주제 표에 그 사실만 적었다.
- 확인한 것: skill 설치 명령 셋과 `npx @google/design.md lint` 는 실제로 실행했다. 확인하지 못한 것: beautifului.dev 와 21st.dev 는 작업한 세션의 네트워크가 막아서 사이트를 직접 보지 못했다. 설치 명령의 모양은 소개 기사와 21st 의 공개 저장소에서 확인했고, 컴포넌트 개수(21개, 12,000개 이상)는 소유자가 적어 준 값이다.

**소비자가 할 일**: 없다. `CLAUDE.md` 가 「CONVENTIONS.md 의 한국어」 를 가리키고 있으면 `.claude/ops/docs/KOREAN.md` 로 고치면 좋다(고치지 않아도 주제 표가 안내한다). 화면이 있는 서비스는 `docs/ADOPT.md` 4절 6번을 보고 디자인 skill, `DESIGN.md`, 네트워크 허용 도메인을 갖춘다.

## 2.1.0 — 사용량 조회와 find-skills 를 없앴다

- `usage-guard.py`(플랜 사용량)와 `tokens.py`(토큰 집계)를 지웠다. `settings.base.json` 의 `statusLine` 과 `SessionStart`·`SubagentStop` 훅도 함께 지웠다. 지휘자 skill 의 「사용량」 절과 관련 시험도 없앴다.
- 이유: 웹 세션에서 값이 들어오는지 확인되지 않았고, 한도가 넉넉한 플랜에서는 쓸 일이 없다. 사용량은 사람이 claude.ai 의 Settings > Usage 에서 본다.
- 템플릿이 공통으로 넣는 훅과 상태줄이 없어졌다. 개인 상태줄 설정이 다시 그대로 쓰인다.
- 템플릿과 시험이 더는 python3 를 쓰지 않는다.
- `ops-find-skills` skill 을 지웠다. claude.ai 계정에 등록한 skill 이 웹 세션에서도 불러와지는 것을 확인했으므로 템플릿에 사본을 둘 이유가 없다. 계정에 등록하는 곳은 claude.ai 의 Customize > Skills 다.

**소비자가 할 일**: 없다. `sync` 가 지워진 파일을 정리하고 `settings.json` 을 다시 만든다. find-skills 를 계속 쓰려면 계정에 등록한다. overlay 나 `orchestrator.local.md` 에 `usage-guard.py` 를 부르는 줄을 직접 적어 두었다면 그 줄을 지운다. 동기화 전에 열어 둔 세션은 지워진 훅을 한동안 부를 수 있으므로 새 세션에서 이어 간다.

## 2.0.0 — 필수만 남기고 줄였다 · 사용량 조회를 상태줄 값으로 · find-skills

규약의 요구가 바뀌는 판이라 major 다. 기계 검사(preflight · postflight)는 그대로이므로 **기존 보고서는 그대로 통과한다.**

**남긴 것**

- L1(기계 검사)과 L2(보고서의 여섯 질문), 원칙 두 줄(무엇이 보장되는지만 정한다 · 거부권).
- 역할별 에이전트 정의와 도구 제한(검증자는 편집 도구 없음, 탐색자는 읽기 전용).
- 계정 소유자가 정한 방침: 모델(기본 Opus 5.5 · 내려도 Sonnet 까지 · Haiku 는 쓰지 않는다 · Fable 은 요청받았을 때만)과 한국어.
- 템플릿과 오버레이의 동작(lock · check · sync · overrides).

**지운 것**

- 지휘자 규약 L3 의 조항 대부분 — 금지에는 대체 경로, 검증자 둘, 통과 판정 재확인, 변이 확인, 출력 자르지 않기, 환경 대표성,
  사용자 판단 지점. 작업을 어떻게 나누고 얼마나 깊게 검증할지는 지휘자가 작업의 크기와 위험에 맞춰 정한다.
- 고정 숫자 — 동시 에이전트 수(최대 2개 · 1개), 「5분 넘게 기다리지 않는다」, 「컨텍스트 25만 안」, 「15만 넘으면 다시 깨우지 않는다」.
- 한도별 모델 지정(「Opus 가 막히면 Sonnet 으로」).
- 규약과 skill 에 붙어 있던 사고 사례 대부분(L2 는 항목마다 한 줄만 남겼다), 브리프 틀의 체크리스트 15개, 「일부러 넣지 않은 것」.
- `.claude/ops/docs/LESSONS.md`(사례 42개). 필요하면 태그 `v1.2.0` 에서 볼 수 있다.
- 분량: 규약 · skill · 틀 · 에이전트 정의를 합쳐 1038줄(73KB)에서 324줄(20KB)로 줄었다.

**바뀐 것**

- 한국어 규칙의 범위를 좁혔다. 사용자에게 보이는 글(화면 문구 · 오류 메시지 · 알림 · 문서 · PR·이슈 본문)만 세 라이브러리를 거친다.
  보고서 · 브리프 · 에이전트 프롬프트는 `fluent-korean` 기준으로만 쓴다. 주석 · 커밋 메시지 · 로그 문자열 · 식별자는 대상이 아니다
  (`fluent-korean` 자신이 이 셋에는 적용하지 말라고 한다). 보고서 틀의 「한국어 산출물」 절을 없애고 검증 결과에 한 줄로 적게 했다.
- 사용량 조회 — `usage-guard.py` 가 문서화되지 않은 주소(`api.anthropic.com/api/oauth/usage`)를 세션 토큰으로 부르던 것을 없앴다.
  Claude Code 가 상태줄 명령에 넘기는 `rate_limits`(문서에 있는 필드)를 캐시에 적고 훅이 그 캐시를 읽는다. 네트워크 호출도,
  토큰·자격 증명 파일 읽기도 없다. `settings.base.json` 에 `statusLine`(60초마다 새로 고침)을 더했다.
- 사용량 훅이 알려 주는 것 — 값과 최소한의 판정(85% 이상 「한도 임박」, 95% 이상 「중지 권고」)만. 에이전트 수나 검증 강도는
  정하지 않는다. 값이 없으면 없다는 사실과 claude.ai 의 Settings > Usage 를 알려 준다. 새 모드 `diag` 가 원인을 가린다.
- 모델별 주간 한도는 상태줄 값에 없어 「사용 금지 모델」 판정이 사라졌다.
- `README.md` 를 한국어 세 라이브러리를 거쳐 다시 썼다.

**더한 것**

- `find-skills` skill — [vercel-labs/skills](https://github.com/vercel-labs/skills) 의 `skills/find-skills`(커밋 `fc1cc73`, MIT)를 그대로
  `.claude/skills/ops-find-skills/` 에 실었다. 폴더 이름만 관리 구역 규칙(`ops-`)에 맞췄고 skill 이름은 `find-skills` 그대로다.
- `test/usage.test.js` — 상태줄 → 캐시 → 훅을 실제로 실행한다.

**확인하지 못한 것**

- 웹(클라우드) 세션이 상태줄을 실행하는지는 문서에 없다. 실행하지 않는 환경에서는 사용량 값이 나오지 않는다.
  서비스 저장소에서 `python3 .claude/ops/bin/usage-guard.py diag` 로 한 번 확인한다.

**소비자가 할 일**

- `sync --ref v2.0.0`. sync 가 `settings.json` 을 다시 만들고 `LESSONS.md` 를 지운다.
- `CLAUDE.md` 에 「한국어가 들어가는 모든 것」 줄을 적어 둔 서비스는 새 범위로 고친다(문구는 `docs/ADOPT.md` 4절 2번).
- `.claude/orchestrator.local.md` 나 서비스 문서가 지휘자 규약의 조항 번호(L3-N)를 가리키면 그 참조를 지운다.
- 저장소 설정의 `statusLine` 은 개인 설정보다 우선하므로 로컬에서 쓰던 개인 상태줄이 템플릿 것으로 바뀐다.
  자기 것을 쓰려면 `docs/ADOPT.md` 9절을 본다.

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
