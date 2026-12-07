---
name: ops-orchestrator
description: 세션을 지휘하는 쪽(에이전트를 띄우고 결과를 받아 머지를 판단하는 쪽)이 알아야 할 것. 에이전트를 띄우는 법, 에이전트 정의, 모델 방침, 사용량 값, 템플릿과 오버레이를 다룬다. 작업 에이전트는 읽지 않는다.
disable-model-invocation: true
---

# 지휘자가 알아야 할 것

세션을 지휘하는 쪽을 위한 문서다. 작업 에이전트의 규약은 `.claude/ops/docs/CONVENTIONS.md` 에 있다. 서비스별 메모가 `.claude/orchestrator.local.md` 에 있으면 함께 읽는다.

이 문서에는 이 저장소의 장치를 쓰는 데 필요한 사실과 계정 소유자가 정한 방침만 적는다. 작업을 어떻게 나눌지, 에이전트를 몇 개 띄울지, 검증을 얼마나 깊게 할지는 지휘자가 작업의 크기와 위험에 맞춰 정한다.

## 에이전트를 띄울 때

- 브리프는 `.claude/ops/templates/brief.md` 에서 시작한다. preflight 에 넘길 값과 보고서 경로가 그 틀에 있다.
- preflight 를 부를 때 `CLAUDE_COAUTHOR="Co-Authored-By: Claude <모델> <noreply@anthropic.com>"` 와 `CLAUDE_SESSION_URL` 을 넘긴다. `<모델>` 은 그 에이전트가 실행되는 모델이다. 버전을 모르면 계열 이름만 적는다. postflight 는 이 줄의 모양을 검사한다.
- 에이전트의 보고서는 완료 알림에서 읽지 않고 `project.env` 의 `REPORT_DIR` 에 있는 파일에서 읽는다. 결론은 맨 앞 `## 요약` 에 있다.
- 구현과 검증은 서로 다른 에이전트에게 맡긴다.

## 에이전트 정의

| 정의 | 쓰는 때 | 고정된 것 |
|---|---|---|
| `ops-implementer` | 구현과 수정 | preflight, 보고서, postflight 를 거치는 흐름. 모델 `claude-opus-5-5` |
| `ops-adversarial-verifier` | 구현자와 분리된 검증 | 편집 도구가 없다. 하위 에이전트를 띄우지 못한다. 모델 `claude-opus-5-5` |
| `ops-explorer` | 코드 위치 찾기 | 읽기 전용이다. 모델 `sonnet` |
| `ops-test-runner` | 테스트를 실행하고 실패만 요약하기 | 코드를 고치지 않는다. 모델 `sonnet` |

정의에 없는 일은 일반 에이전트로 띄운다. 일반 에이전트는 지휘 세션의 모델을 물려받는다. 지휘 세션이 Opus 5.5 가 아니면 `model` 인자를 준다.

## 모델

계정 소유자가 정한 방침이다.

| 모델 | 쓰는 때 |
|---|---|
| Opus 5.5 | 기본값이다. |
| Sonnet | 검색이나 기계적인 수정처럼 판단이 적은 작업에 쓴다. 이보다 낮은 모델은 쓰지 않는다. |
| Haiku | 쓰지 않는다. |
| Fable | 계정 소유자가 요청한 작업에만 쓴다. 요청은 그 작업에만 유효하다. |

`Agent` 도구의 `model` 인자는 별칭(`opus`, `sonnet`)만 받는다. Fable 을 썼으면 누가 요청했는지 보고서에 적는다.

## 사용량

플랜 사용량은 Claude Code 가 상태줄 명령에만 넘긴다. 어떤 한도가 있는지는 플랜마다 다르다(5시간 한도가 없는 플랜도 있다). 도구는 들어온 한도만 보여 준다. 상태줄(`usage-guard.py statusline`)이 그 값을 저장소 밖 파일에 적어 두고, 훅이 `SessionStart` 와 `SubagentStop` 때 그 값을 알려 준다.

- 95% 이상이면 훅이 중지를 권한다. 이때 새 에이전트를 띄우면 작업 도중에 한도에 걸릴 수 있다.
- 값은 세션의 첫 응답 뒤부터 들어온다. 상태줄을 실행하지 않는 환경에서는 값이 없다. 웹 세션이 상태줄을 실행하는지는 문서에 없으므로 `diag` 로 확인한다.
- 값이 없을 때 정확한 수치는 사람이 claude.ai 의 Settings > Usage 에서 본다. `/usage` 는 사람이 입력하는 명령이다.
- 모델별 주간 한도는 이 값에 들어 있지 않다.

```bash
python3 .claude/ops/bin/usage-guard.py manual   # 지금 받아 둔 값
python3 .claude/ops/bin/usage-guard.py diag     # 값이 나오지 않을 때 원인 확인
python3 .claude/ops/bin/tokens.py --by-agent    # 이 기기의 로그로 집계한 토큰 수 (플랜 한도와는 다른 값이다)
```

## 템플릿과 오버레이

규약, 스크립트, 틀, 에이전트 정의는 템플릿 저장소가 정본이다. 각 서비스는 버전을 고정해서 받는다(`.claude/ops.lock`).

- 공통 부분을 고칠 때는 템플릿에서 고치고 `VERSION` 과 `CHANGELOG.md` 를 올린다. 서비스는 동기화 워크플로를 실행하거나 `node .claude/ops/bin/claude-ops.js sync --ref vX.Y.Z` 로 받는다.
- 서비스 저장소에서 관리 파일을 직접 고치면 `claude-ops check` 가 실패한다. 급하면 `ops.lock` 의 `overrides` 에 경로와 사유를 적고, 같은 변경을 템플릿에 반영한 뒤 지운다.
- 서비스에만 해당하는 내용은 오버레이에 둔다. 오버레이는 `CLAUDE.md`, `.claude/project.env`, `.claude/settings.overlay.json`, `.claude/orchestrator.local.md`, `.claude/rules/`, 이름이 `ops-` 로 시작하지 않는 에이전트와 skill 이다.
