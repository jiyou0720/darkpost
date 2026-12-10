# darkpost 다이어그램

다이어그램은 역할을 색상으로 구분하고, 같은 내용의 Mermaid 원본과 SVG를 함께 관리합니다. 문서에는 SVG를 먼저 표시해 GitHub의 테마·Mermaid 버전에 따라 색상과 배치가 달라지지 않도록 했습니다. 원본 코드는 각 그림 아래에서 펼칠 수 있습니다.

## 읽는 방법

| 색 | 역할 | 표시 방식 |
|---|---|---|
| 파랑 | 입력·원본 데이터 | 데이터 이름 또는 입력 단계 번호 |
| 보라 | 실험 설정·평가 확장 | 설정·확장 이름과 점선 경로 |
| 주황 | 분석 처리·호출 | 처리 단계와 외부 API 이름 |
| 청록 | 분석 결과·채점·검토 | 출력 또는 평가 결과 이름 |
| 회색 | 저장소·실행 경계·다른 영역의 참조 | 저장소 모양, 영역 이름 또는 참조 엔터티 |

색상 외에 번호·라벨·실선/점선·ERD 관계 기호를 함께 사용합니다. 흰 배경에 짙은 글자색을 고정하고, 본문에서는 그림을 눌러 원본 크기로 볼 수 있습니다. 글자가 작으면 전체 ERD를 축소해서 읽는 대신 해당 영역과 [전체 필드 사전](../erd-fields.md)을 확인합니다.

## 그림 목록

| 그림 | 렌더링 | Mermaid 원본 |
|---|---|---|
| 전체 시스템 구성 | [SVG](assets/architecture-overview.svg) | [원본](architecture-overview.mmd) |
| 호출·응답 저장 순서 | [SVG](assets/sequence-call.svg) | [원본](sequence-call.mmd) |
| 재개·채점 순서 | [SVG](assets/sequence-score.svg) | [원본](sequence-score.mmd) |
| 로컬 실행 환경 | [SVG](assets/deployment.svg) | [원본](deployment.mmd) |
| 사용자 흐름 | [SVG](assets/workflow.svg) | [원본](workflow.mmd) |
| 화면 이동 | [SVG](assets/screens.svg) | [원본](screens.mmd) |
| 데이터 관계 개요 | [SVG](assets/erd-overview.svg) | [원본](erd-overview.mmd) |
| 데이터·정답 ERD | [SVG](assets/erd-data.svg) | [원본](erd-data.mmd) |
| 실험 설정 ERD | [SVG](assets/erd-config.svg) | [원본](erd-config.mmd) |
| 호출·응답 ERD | [SVG](assets/erd-execution.svg) | [원본](erd-execution.mmd) |
| 채점·검토 ERD | [SVG](assets/erd-scoring.svg) | [원본](erd-scoring.mmd) |

## 수정과 재생성

원본 `.mmd`와 문서의 접힌 Mermaid 코드를 함께 수정합니다. [공통 설정](mermaid-config.json)은 폰트·색·간격·한글 줄바꿈 폭을 지정합니다. 제품 런타임에 Mermaid 의존성을 추가하지 않습니다.

렌더러는 `@mermaid-js/mermaid-cli@12.2.0`을 사용합니다. Node.js와 로컬 Chromium 계열 브라우저가 필요하며, 다음은 PowerShell 예시입니다. 브라우저 경로는 실제 설치 경로로 바꿉니다.

```powershell
$diagramToolRoot = Join-Path $env:TEMP 'darkpost-diagram-tools'
$env:PUPPETEER_SKIP_DOWNLOAD = 'true'
npm install --prefix $diagramToolRoot --no-audit --no-fund @mermaid-js/mermaid-cli@12.2.0
$diagramCliPath = Join-Path $diagramToolRoot 'node_modules/@mermaid-js/mermaid-cli/src/cli.js'
python docs/tools/render_diagrams.py --cli $diagramCliPath --browser 'C:\Program Files\Google\Chrome\Application\chrome.exe'
python docs/tools/render_diagrams.py --check
```

`--check`는 Node·브라우저 없이 SVG의 존재·XML 형식, 원본/설정 해시와 문서에 포함한 원본의 일치를 검사합니다. 실제 색상·선 겹침·한글 줄바꿈·좁은 화면의 가독성은 렌더링한 이미지도 확인해야 합니다. 서체 파일은 SVG에 포함하지 않으며 시스템의 맑은 고딕·기본 글꼴을 사용합니다.
