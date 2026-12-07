---
name: ops-orchestrator
description: 세션을 지휘하는 쪽(에이전트를 띄우고 결과를 받아 머지를 판단하는 쪽)이 알아야 할 것. 에이전트를 띄우는 법, 에이전트 정의, 모델 방침, 템플릿과 오버레이를 다룬다. 작업 에이전트는 읽지 않는다.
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

## 템플릿과 오버레이

규약, 스크립트, 틀, 에이전트 정의는 템플릿 저장소가 정본이다. 각 서비스는 버전을 고정해서 받는다(`.claude/ops.lock`).

- 공통 부분을 고칠 때는 템플릿에서 고치고 `VERSION` 과 `CHANGELOG.md` 를 올린다. 서비스는 동기화 워크플로를 실행하거나 `node .claude/ops/bin/claude-ops.js sync --ref vX.Y.Z` 로 받는다.
- 서비스 저장소에서 관리 파일을 직접 고치면 `claude-ops check` 가 실패한다. 급하면 `ops.lock` 의 `overrides` 에 경로와 사유를 적고, 같은 변경을 템플릿에 반영한 뒤 지운다.
- 서비스에만 해당하는 내용은 오버레이에 둔다. 오버레이는 `CLAUDE.md`, `.claude/project.env`, `.claude/settings.overlay.json`, `.claude/orchestrator.local.md`, `.claude/rules/`, 이름이 `ops-` 로 시작하지 않는 에이전트와 skill 이다.
