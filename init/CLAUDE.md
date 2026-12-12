# <서비스 이름> — 세션 작업 지침

<한 줄: 이 서비스가 무엇인가.>

## 에이전트 작업 규약

공통 규약은 템플릿(claude-ops)에서 온다 — `.claude/ops.lock` 이 버전을 고정한다. 관리 파일은 여기서 고치지 않는다.

```bash
bash .claude/ops/bin/preflight.sh    # 시작 전
bash .claude/ops/bin/postflight.sh   # 끝낸 뒤 — 보고서(맨 앞 요약 20줄)·L2 답변·트레일러·관리 파일
```

- 작업 에이전트: `.claude/ops/docs/CONVENTIONS.md`. 주제별 문서(한국어, UI)의 목록이 그 문서 맨 앞에 있다. 보고서 틀 `.claude/ops/templates/report.md`.
- **세션을 지휘한다면**(에이전트를 띄운다면) 먼저 `.claude/skills/ops-orchestrator/SKILL.md` 와
  `.claude/orchestrator.local.md` 를 읽는다(사람은 `/ops-orchestrator`).
- 한국어: 사용자에게 보이는 글(화면 문구·문서·PR 본문)은 세 라이브러리를 거친다. 쓰는 동안 `fluent-korean`, 쓴 뒤 `korean`(윤문),
  내보내기 전 `humanize-korean`(im-not-ai) 순서다. 보고서와 브리프는 `fluent-korean` 기준으로만 쓰고, 주석과 커밋 메시지는
  프로젝트 관례를 따른다. 자세한 규칙은 `.claude/ops/docs/KOREAN.md`. 이 저장소에 놓인 경로(없으면 이 줄을 지운다):
  `<fluent-korean 기준 파일>` · `<korean skill>` · `<humanize-korean skill>`
- UI: 화면을 만들거나 고칠 때는 `.claude/ops/docs/UI.md` 를 읽는다. 컴포넌트는 beautifului.dev(AI 기능 화면)와 21st.dev(일반)에서 먼저 찾고,
  디자인 규칙은 저장소 루트의 `DESIGN.md` 를 따른다(화면이 없는 저장소면 이 줄을 지운다).
- 프로젝트별 값은 `.claude/project.env`, 이 저장소만의 Claude Code 설정은 `.claude/settings.overlay.json`.

## 구조

| 경로 | 역할 |
|---|---|
| | |

## 불변식

<!-- 「빼면 에이전트가 실수하는가」 로 거른 규칙만. 규칙 한 문장 + 근거 이슈 번호. -->

검증: <VERIFY_CMD 와 같은 명령 · 실행 확인 방법>
