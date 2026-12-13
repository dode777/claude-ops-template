# claude-ops-template

여러 Claude Code 에이전트에게 무인으로 작업을 맡겨 실제 서비스를 만들 때 쓰는 운영 규약과 도구를 모아 둔 저장소다. 이 저장소가 정본이다. 각 서비스 저장소는 버전을 고정해서 규약과 도구를 받아 간다. 그 서비스에만 해당하는 지식은 자기 저장소의 오버레이 파일에 적는다.

> 템플릿 + 서비스 오버레이 = 그 서비스에 맞는 Claude 운영

## 들어 있는 것

이 템플릿은 에이전트가 해야 할 일을 빠뜨리고도 그 사실을 알리지 않는 상황을 막으려고 만들었다. 그래서 규약은 구현 방법을 정하지 않고 무엇이 보장되는지만 묻는다. 요구를 따르지 않았다면 보고서에 이유를 적으면 된다. 규약에 없는 것은 Claude 의 판단에 맡긴다.

규약은 주제별로 나뉘어 있다.

| 주제 | 문서 | 내용 |
|---|---|---|
| 작업 규약 | `CONVENTIONS.md` | 기계가 검사하는 항목(L1)과 보고서에 답을 적는 질문 여섯 가지(L2)다. 작업을 시작하기 전에 `preflight.sh` 를 실행하고 끝낸 뒤에 `postflight.sh` 를 실행한다. 주제별 문서의 목록도 이 문서 맨 앞에 있다. |
| 한국어 | `KOREAN.md` | 화면 문구, 문서, PR 본문처럼 사용자에게 보이는 글은 세 라이브러리를 순서대로 거친다. 글을 쓰는 동안에는 [fluent-korean](https://github.com/snflkd/fluent-korean) 을 기준으로 삼는다. 다 쓴 뒤에는 [korean](https://github.com/airoasting/korean) 으로 윤문하고 [im-not-ai](https://github.com/epoko77-ai/im-not-ai) 로 마지막 점검을 한다. 보고서와 브리프는 fluent-korean 기준으로만 쓴다. 주석과 커밋 메시지는 프로젝트 관례를 따른다. 템플릿은 세 라이브러리를 포함하지 않는다. 저장소에 없으면 에이전트가 작업할 때 임시로 받아서 쓴다. |
| UI | `UI.md` | 화면을 직접 만들기 전에 먼저 찾는다. AI 기능 화면은 [beautifului.dev](https://www.beautifului.dev) 에서, 일반 컴포넌트는 [21st.dev](https://21st.dev) 에서 `npx shadcn` 한 줄로 가져온다. 감각은 Taste Skill, UI Skills, Emil Design Engineering 같은 skill 로 입힌다. 저장소 루트의 `DESIGN.md` 에 규칙을 적어 두고 화면마다 그 값을 쓴다. |
| 코드 스타일 | 없음 | 템플릿은 정하지 않는다. 프로젝트의 `CLAUDE.md` 와 린터 설정을 따른다. |
| 지휘와 모델 | 지휘자 skill | 세션을 지휘하는 쪽이 알아야 할 사실만 담았다. 에이전트를 띄우는 법, 에이전트 정의, 모델 방침, 템플릿과 오버레이를 다룬다. 기본 모델은 Opus 5.5 다. 가벼운 작업은 Sonnet 까지만 낮추고 Haiku 는 쓰지 않는다. Fable 은 계정 소유자가 요청한 작업에만 쓴다. |

주제별 문서는 `.claude/ops/docs/` 에 있다. 작업 규약은 항상 읽고 나머지는 작업에 해당할 때만 읽는다. 새 주제가 생기면 같은 폴더에 문서를 하나 더하고 작업 규약의 주제 표에 한 줄을 더한다.

규약 말고 들어 있는 것은 다음과 같다.

| 구성 | 내용 |
|---|---|
| 에이전트 정의 | 구현자, 적대적 검증자, 탐색자, 테스트 실행자 네 가지다. 검증자에게는 편집 도구가 없고 탐색자는 읽기만 한다. |
| 도구 | `claude-ops` 는 동기화와 검사를 맡는다. `run-quiet.sh` 는 긴 출력을 파일에 남기고 화면에는 요약만 보여 준다. |
| CI 예시 | [`ci/`](ci/) 에 있다. 내용이 같은 커밋은 전체 테스트를 한 번만 실행하고 테스트 묶음은 동시에 실행한다. |

## 배포 방식

클라우드 세션은 저장소에 적어 둔 플러그인 설정이나 마켓플레이스 설정을 설치하지 않는다. 저장소에 커밋된 `CLAUDE.md`, `.claude/` 아래의 `agents`·`skills`·`rules`, 훅만 읽어 들인다. 그래서 규약 파일은 각 서비스 저장소에 실제로 들어 있어야 한다.

파일을 복사해 두면 저장소마다 내용을 따로 고치기 시작한다. 이 템플릿은 그 문제를 세 가지 장치로 막는다. `.claude/ops.lock` 은 받은 버전과 파일별 해시를 기록한다. `claude-ops check` 는 PR 마다 관리 파일이 lock 과 같은지 검사한다. 동기화 워크플로는 새 버전을 PR 로 올린다. Dependabot 이 의존성을 관리하는 방식과 같다. 다른 배포 방식과 비교한 표는 [`docs/DESIGN.md`](docs/DESIGN.md) 에 있다.

아래 그림에서 왼쪽이 이 템플릿이고 오른쪽이 서비스 저장소다.

```
 claude-ops-template (정본, 태그 vX.Y.Z)            서비스 저장소
 ├─ payload/                    ──── sync ────▶   ├─ .claude/ops/ …                 관리 파일
 │   ├─ .claude/ops/ …                            ├─ .claude/agents/ops-*.md          (check: 고치면 실패)
 │   ├─ .claude/agents/ops-*.md                   ├─ .claude/skills/ops-*/
 │   ├─ .claude/skills/ops-*/                     ├─ .claude/settings.json          생성물 = base + overlay
 │   └─ .claude/ops/settings.base.json            ├─ .claude/settings.overlay.json  ┐
 ├─ init/  오버레이 빈 틀 (init 이 한 번만)  ───▶  ├─ .claude/project.env           │ 오버레이
 ├─ ci/    CI 예시                                ├─ .claude/orchestrator.local.md  │ (sync 가 쓰지 않음)
 ├─ docs/  설계 · 도입 절차                        ├─ CLAUDE.md (서비스 지식)        ┘
 └─ test/  자체 시험                               ├─ .claude/ops.lock               출처·커밋·파일별 sha256
                                                  └─ .github/workflows/claude-ops-{check,sync}.yml
                                                       check: PR 마다 lock 대조 · sync: 수동 실행(주기는 선택) → PR
```

## 설치

새 서비스에 붙이는 절차는 [`docs/ADOPT.md`](docs/ADOPT.md) 에 단계별로 적혀 있다. 그 문서의 명령을 그대로 복사해서 쓰면 된다. 핵심 명령은 아래 세 줄이다.

```bash
TEMPLATE_URL=https://github.com/<계정>/claude-ops-template.git
rm -rf /tmp/claude-ops-template && git clone --quiet --depth 1 "$TEMPLATE_URL" /tmp/claude-ops-template
node /tmp/claude-ops-template/bin/claude-ops.js init --source "$TEMPLATE_URL" --ref latest
```

명령을 실행한 뒤에는 `.claude/project.env` 와 `CLAUDE.md` 를 채우고 `claude-ops check` 를 실행한 다음 커밋한다.

## 업데이트

서비스 저장소에서는 Actions 탭에서 `claude-ops-sync.yml` 워크플로를 수동으로 실행한다. 템플릿이 바뀌었으면 워크플로가 PR 을 만든다. 주기적으로 실행하려면 워크플로 파일에 `schedule` 을 직접 추가한다. 터미널에서는 아래 명령으로 받는다.

```bash
node .claude/ops/bin/claude-ops.js sync --ref latest
```

템플릿을 고칠 때는 `VERSION` 과 `CHANGELOG.md` 를 함께 고쳐서 PR 을 올린다. `test` 워크플로가 통과하면 merge 커밋으로 머지한다. squash 로 머지하면 브랜치 커밋이 사라지기 때문에 그 커밋을 고정해 둔 서비스의 정밀 검사가 실패한다. 머지된 뒤에는 태그 워크플로가 main 에 `vX.Y.Z` 태그를 붙인다.

## 서비스 저장소에서 급하게 고쳐야 할 때

관리 파일을 서비스 저장소에서 바로 고쳐야 한다면 `.claude/ops.lock` 의 `overrides` 에 경로와 사유를 적는다.

```json
"overrides": [{ "path": "…", "reason": "…" }]
```

사유가 비어 있으면 검사가 실패한다. 사유가 있으면 검사는 통과하지만 경고를 계속 출력한다. 같은 변경을 템플릿에 반영하고 서비스가 그 버전을 받은 뒤에 `overrides` 항목을 지운다. 자세한 규칙은 [`docs/DESIGN.md`](docs/DESIGN.md) 3절에 있다.

## 템플릿 자체 시험

```bash
node test/run.js
```

시험은 임시 저장소를 만들어서 실제 명령을 실행한다. 시험하는 대상은 `claude-ops` 의 `init`·`sync`·`check`, 일부러 잘못 쓴 보고서를 넣었을 때의 preflight·postflight 판정, `run-quiet.sh`, `ci/` 의 스크립트다. 실행하려면 Node 18 이상, git, bash 가 필요하다. 따로 설치할 패키지는 없다.

## 라이선스

이 저장소의 라이선스는 아직 정하지 않았다. 소유자가 결정할 일이다. 공개 저장소에서 그대로 가져온 파일은 없다. 공개 자료에서 참고한 것은 아이디어 수준이다. 예를 들어 검증자 에이전트에게 편집 도구를 주지 않고 기본 판정을 실패로 두는 방식은 Anthropic 이 공개한 예제와 방향이 같다.
