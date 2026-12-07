# 에이전트 브리프 틀

지휘자가 작업 에이전트를 띄울 때 복사해서 채운다. 이 저장소의 장치에 필요한 값만 고정돼 있다. 나머지는 작업에 맞게 쓴다.

```
## 작업 위치
- 저장소: <절대 경로>
- 브랜치: `<새 브랜치 이름>` (다른 worktree 가 체크아웃해 둔 이름은 쓰지 않습니다)
- 시작하기 전에 실행:
  `CLAUDE_COAUTHOR="Co-Authored-By: Claude <모델> <noreply@anthropic.com>" CLAUDE_SESSION_URL="<세션 링크>" bash .claude/ops/bin/preflight.sh`
  `<모델>` 은 당신이 실행되는 모델입니다. 환경이 알려 주는 모델과 계열이 다르면 환경의 것으로 바꿔서 다시 실행하고, 그 사실을 보고서에 적으세요.
- 규약: `.claude/ops/docs/CONVENTIONS.md`
- 손대지 말 것: <경로>

## 맥락
<서비스가 무엇이고 이 작업이 왜 필요한지>

## 할 일
<무엇이 보장돼야 하는지>

## 검증
<실제로 실행해서 확인할 것. 환경 제약은 project.env 의 ENV_NOTES 를 옮겨 적는다>

## 마무리
- 보고서를 `.claude/ops/templates/report.md` 형식으로 `<REPORT_DIR>/<브랜치명의 / 를 - 로 바꾼 이름>.md` 에 씁니다.
- 커밋한 뒤 `bash .claude/ops/bin/postflight.sh` 를 통과시킵니다.
- `git push -u origin <브랜치명>` 으로 푸시합니다. PR 생성과 머지는 하지 않습니다.
```
