# UI

화면을 만들거나 고칠 때 읽는다. 직접 만들기 전에 먼저 찾는다. 찾는 순서는 프로젝트에 이미 있는 컴포넌트, 아래 자료, 직접 구현이다.

컴포넌트 자료 두 곳은 React, Tailwind, shadcn/ui 를 쓰는 프로젝트에 해당한다. 디자인 skill 과 `DESIGN.md` 는 스택과 관계없이 쓴다.

## 컴포넌트를 가져올 곳

| 필요한 것 | 찾는 곳 | 설치 |
|---|---|---|
| AI 기능 화면. Thinking 표시, 스트리밍 텍스트, 승인 카드처럼 AI 제품에만 필요한 컴포넌트 21개가 있다. | [beautifului.dev](https://www.beautifului.dev) | `npx shadcn@latest add https://www.beautifului.dev/r/<이름>.json` |
| 일반 컴포넌트. 12,000개 넘게 있고 히어로, 버튼, AI 챗 같은 카테고리별로 미리보기를 보면서 고른다. | [21st.dev](https://21st.dev) | `npx shadcn@latest add "https://21st.dev/r/<작성자>/<이름>"` |

- 에이전트 승인 화면 같은 AI 기능 UI 는 직접 만들지 않고 beautifului.dev 에서 먼저 찾는다.
- 가져온 컴포넌트는 프로젝트의 코드가 된다. 색, 글꼴, 간격은 `DESIGN.md` 에 맞게 고쳐서 쓴다.
- 클라우드 세션의 기본 네트워크 설정은 두 사이트를 막는다. 막히면 환경 설정의 허용 도메인에 `www.beautifului.dev` 와 `21st.dev` 를 더해 달라고 사람에게 알린다. 받지 못한 컴포넌트를 받았다고 적지 않는다.
- 컴포넌트 개수는 2026년 12월 기준이다.

## 감각을 입히는 skill

| skill | 다루는 것 | 설치 (저장소 루트에서) |
|---|---|---|
| Taste Skill | 레이아웃, 타이포그래피, 색, 간격, 모션. 회사 사이트와 랜딩 페이지에 맞다. | `npx skills@latest add Leonxlnx/taste-skill --skill design-taste-frontend -a claude-code -y` |
| UI Skills | 간격, 위계, 타이포그래피, 작은 레이아웃 문제를 정리한다. | `npx skills@latest add ibelick/skills --skill baseline-ui -a claude-code -y` |
| Emil Design Engineering | 애니메이션과 인터랙션의 세부를 다룬다. | `npx skills@latest add emilkowalski/skills --skill emil-design-eng -a claude-code -y` |

- 명령은 skill 을 `.claude/skills/<이름>/` 에 넣는다. 커밋해 두면 클라우드 세션에서도 읽힌다. 모든 저장소에서 쓰려면 claude.ai 의 Customize > Skills 에 올린다.
- Taste Skill 은 자료 파일까지 약 40MB 이고, 딸린 스크립트를 실행하려면 Node 22 이상과 Chrome 이 필요하다.
- 설치는 사람이 정한다. 에이전트는 설치돼 있는 skill 을 화면 작업에 쓰고, 없으면 없는 대로 작업한다.

## DESIGN.md

`DESIGN.md` 에 규칙을 적어 두면 다음 화면부터 톤이 흔들리지 않는다.

- UI 가 있는 프로젝트는 저장소 루트에 `DESIGN.md` 를 둔다. 서비스가 소유하는 파일이고 템플릿은 덮어쓰지 않는다.
- 형식은 [google-labs-code/design.md](https://github.com/google-labs-code/design.md) 를 따른다. 맨 위 YAML 에 색, 글꼴, 간격 같은 토큰을 적고, 그 아래에 이유와 규칙을 글로 적는다. 절은 Overview, Colors, Typography, Layout, Elevation & Depth, Shapes, Motion & Micro-interaction, Voice & Content Strategy, Components, Do's and Don'ts 순서다. 필요한 절만 쓴다.
- 화면 작업을 시작하기 전에 `DESIGN.md` 를 읽고 거기 있는 값을 쓴다. 없는 값이 필요하면 `DESIGN.md` 에 먼저 더한다.
- `DESIGN.md` 가 없으면 첫 화면을 만들 때 함께 만든다. 이미 화면이 있는 프로젝트는 거기서 뽑는다. `ibelick/skills` 의 `create-design-md` skill 이 이 일을 한다.
- 형식 검사는 `npx @google/design.md lint DESIGN.md` 로 한다. 형식은 아직 alpha 판이다.
