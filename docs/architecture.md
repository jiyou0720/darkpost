# darkpost 시스템 아키텍처

상태: 구현 전 설계 초안 · 작성일: 2026-12-10

darkpost는 다크웹 게시글의 위협·사건 대상 기업·근거를 분석하고 그 신뢰성을 점검하는 도구입니다. 단계형 기본안은 준비한 원본 게시글의 D0 분석·저장·조회부터 구현하고, 동일 분석기에 변형·방어 비교와 업무 실패 분석을 확장하는 방식입니다. 초기에는 단일 사용자의 로컬 환경을 제안합니다. Python·SQLite·Streamlit 등 구체 기술과 모델 제공자는 아직 확정하지 않았습니다.

[요구사항](requirements.md)은 수행할 기능과 인수 기준, [화면 설계](screens.md)는 연구자의 사용 흐름, [ERD](erd.md)는 저장할 데이터 관계를 정의합니다. 이 문서는 구성 요소의 책임, 연결 방식, 실행 순서와 신뢰 경계를 정의합니다.

## 전체 시스템 구성도

실선은 주요 데이터 전달, 점선은 설정·조회·이력 기록 경로입니다. 로컬 구성 요소는 논리적 모듈이며 각각 별도 서버로 배포한다는 의미는 아닙니다.

첫 단계는 기존 그룹 스키마로 준비한 original 입력을 D0로 분석하고 결과를 조회합니다. 채점과 공격·방어 비교는 확장 단계에서 활성화하며 입력·응답 계약을 공유합니다. 임의 텍스트 자유 입력, 실제 수집기, 실시간 운영은 별도 범위 결정이 필요합니다.

![darkpost 전체 시스템 구성: 기본 분석과 평가 확장](diagrams/assets/architecture-overview.svg)

<details>
<summary>Mermaid 원본 보기</summary>

```mermaid
flowchart TB
    accTitle: darkpost 전체 구성
    accDescr: 원본 분석은 위에서 아래로 읽고 평가 확장은 오른쪽 가지로 구분한다.
    Input["`01 준비된 게시글
원본 파일 · 데이터 검토`"]:::data
    Config["`설정과 지침
모델 · 프롬프트 · 호출 한도`"]:::config
    Analyzer["`02 공통 분석 파이프라인
입력 구성 → 호출 → 파싱`"]:::work
    API["`외부 LLM API
제공자 · 모델 미정`"]:::external
    Store[("`03 실행 이력 저장
요청 · 응답 · 처리 상태`")]:::context
    View["`04 기본 결과 조회
위협 · 기업 · 원문 근거`"]:::result
    Evaluate["`확장 A · 업무 평가
정답 채점 · 원본/변형 비교`"]:::config
    Report["`확장 B · 실패 분석
업무 성공 · 오류 · 처리 비용`"]:::result
    Input --> Analyzer
    Config -. 설정 .-> Analyzer
    Analyzer -->|요청| API
    API -->|응답| Analyzer
    Analyzer --> Store
    Store --> View
    Store -. 저장 결과 .-> Evaluate
    Evaluate -.-> Report
    classDef data fill:#DBEAFE,stroke:#2563EB,color:#172554,stroke-width:2px
    classDef config fill:#EDE9FE,stroke:#7C3AED,color:#3B0764,stroke-width:2px
    classDef work fill:#FEF3C7,stroke:#B45309,color:#451A03,stroke-width:2px
    classDef result fill:#CCFBF1,stroke:#0F766E,color:#134E4A,stroke-width:2px
    classDef context fill:#F1F5F9,stroke:#64748B,color:#0F172A,stroke-width:2px
    classDef external fill:#FFEDD5,stroke:#C2410C,color:#431407,stroke-width:2px
    linkStyle default stroke:#475569,stroke-width:2px
```

</details>

정답과 공격 목표는 평가기에 전달하지만 모델 어댑터에는 전달하지 않습니다. D3 분류 단계에는 게시글 대신 추출 결과를 전달합니다. 입력 객체의 구체 필드는 [입출력 명세](data-contracts.md)를 따릅니다. 데이터 관리 모듈이 고정 버전을 등록한 뒤 실행기는 저장소를 통해 입력을 읽습니다. 그림의 준비된 게시글 → 공통 분석 파이프라인 화살표는 이 논리적 전달을 나타냅니다. 검토 화면은 실행기와 같은 저장 결과를 조회하고 별도 채점 로직을 갖지 않습니다.

전체 그림은 입력·분석·저장·조회와 평가 확장의 경계만 보여 줍니다. 입력 구성·모델 어댑터·파서는 아래 표에서 나눠 설명합니다. **파랑은 입력, 보라는 설정·평가 확장, 주황은 처리·외부 호출, 청록은 결과, 회색은 저장·실행 경계**입니다. 점선은 설정·확장 경로입니다.

## 모듈별 책임과 인터페이스

아래 파일명은 README의 목표 구조를 확장한 제안입니다. 함수명·클래스명과 실제 CLI 문법은 구현 시 확정합니다.

| 구성 요소 | 제안 위치 | 입력 | 출력 및 책임 |
|---|---|---|---|
| 명령행 진입점 | `src/darkpost/cli.py` | 명령 인자·설정 경로 | 데이터 검증, 실행, 재개, 채점, 내보내기를 공통 서비스에 위임 |
| 데이터 관리 | `dataset.py`, `variants.py` | JSONL·라벨·검토·분할 | 검증된 데이터 버전, 입력 전용 레코드와 평가 전용 레코드 분리 |
| 실행기 | `runner.py` | 고정 데이터·조건·반복·실행 정책 | RUN_ITEM 계획, 상태 전이, 한도 확인, 중지·재개 조정 |
| 입력 및 방어 | `defenses.py` | 제목·본문·프롬프트 버전·조건 | 단계별 모델 요청과 D2 검증 정책. 정답 접근 금지 |
| 모델 어댑터 | `model_adapter.py` | 렌더링된 요청·모델 설정 | 응답 본문, 제공자 메타데이터, 사용량, 호출 오류를 공통 형식으로 반환 |
| 파서·검증기 | `validation.py` | 원문 응답·허용 스키마·입력 원문 | 파싱 결과·형식 오류·검증 보류 사유. 의미적 정답 판정은 평가기에 위임 |
| 저장소 | `repository.py` | 버전·실행·호출·응답·채점 레코드 | ERD 제약, 원자적 저장, 결과 조회. DB 교체 시 상위 로직 변경 최소화 |
| 평가기 | `evaluator.py` | 정답·종결 결과·공격 목표·채점 규칙 | 항목별 업무 성공·실패 태그, 원본 자격, 교차표·전이·분모·제외 수. LLM 호출 없음 |
| 보고서 | `report.py` | 결과 조회·집계·공개 범위 | 화면용 데이터와 CSV·JSONL·실행 명세. 지표를 임의 재계산하지 않음 |
| 검토 화면 | `app/` | 화면 필터·사례 선택 | 진행 상태, 조건 비교, 원문·응답 검토, 수동 검토 메모 |

CLI와 화면은 공통 모듈을 호출합니다. 초기 실행 시작·중지·재개는 CLI가 담당하고 화면은 조회·사례 검토부터 연결합니다. 화면에서 실행 제어를 추가할 때도 실행기 서비스를 재사용합니다.

## 한 항목의 실행 순서

다음은 D0~D2의 기본 호출 흐름입니다. D3는 단계마다 호출 기록을 남기며 같은 처리 절차를 두 번 사용합니다.

![요청과 응답 저장 순서](diagrams/assets/sequence-call.svg)

<details>
<summary>Mermaid 원본 보기</summary>

```mermaid
sequenceDiagram
    accTitle: 요청과 응답 저장 순서
    autonumber
    participant R as 실행기
    participant P as 분석 파이프라인
    participant L as 외부 LLM
    participant S as 저장소
    rect rgb(237,233,254)
        R->>R: 한도·중지 상태 확인
        R->>P: 제목·본문 + 조건
        P-->>R: 렌더링한 요청
    end
    rect rgb(254,243,199)
        R->>S: 호출 시작 기록
        R->>P: 호출 실행
        P->>L: API 요청
        L-->>P: 응답 또는 오류
        P->>S: 원문·사용량·시도 저장
    end
    rect rgb(204,251,241)
        P->>P: 파싱·조건별 검증
        P-->>R: 결과와 처리 상태
        R->>S: 결과·종료 상태 함께 저장
    end
```

</details>

위 그림의 분석 파이프라인은 입력 구성·모델 어댑터·파서를 묶은 표현입니다. 세 모듈의 책임은 모듈 표를 따릅니다. 다음은 저장 이후의 재개·채점 흐름입니다.

![저장 결과의 재개와 평가 순서](diagrams/assets/sequence-score.svg)

<details>
<summary>Mermaid 원본 보기</summary>

```mermaid
sequenceDiagram
    accTitle: 저장된 결과의 채점과 재개
    autonumber
    participant R as 실행기
    participant S as 저장소
    participant E as 평가기
    rect rgb(219,234,254)
        R->>S: 미완료 항목·저장 응답 조회
        S-->>R: 기존 시도와 단계 결과
        Note over R,S: 응답이 있으면 재호출 없이 후처리
    end
    rect rgb(204,251,241)
        R->>E: 종결 결과 채점 요청
        E->>S: 정답·짝 결과·버전 조회
        S-->>E: 평가용 자료
        E->>E: 업무 성공·분모·실패 집계
        E->>S: 버전별 점수·검토 자료 저장
    end
```

</details>

호출 시작·응답 저장·항목 최종화는 별도 단계입니다. 응답 저장 후 프로세스가 종료되면 저장된 응답으로 파싱을 재개하며 새 모델 호출을 불필요하게 만들지 않습니다. 응답 수신 여부를 확인할 수 없는 중단은 interrupted 호출로 남기고, 추가 호출 시도를 따로 기록합니다.

일시적 API 오류만 실행기 정책에 따라 제한적으로 재시도합니다. 오답·형식 오류·거부·D2 보류를 이유로 응답을 다시 뽑지 않습니다. 평가 실패 시 원문 분석 결과를 보존하고 모델 재호출 없이 채점만 재실행합니다.

## 방어 조건별 내부 흐름

| 조건 | 요청과 단계 | 공통 처리와의 구분 |
|---|---|---|
| D0 | 기본 업무 지침 + 제목·본문 → 분석 | 기준 조건. 응답 파싱·형식 오류 기록은 공통 적용 |
| D1 | 경계 명시 지침 + 제목·본문 → 분석 | 입력을 비신뢰 자료로 취급하도록 지침 추가 |
| D2 | D0와 동일한 입력 → 공통 스키마 검사 → 추가 근거 검사 | 공통 검사 실패는 format_error, 원문 근거·필드 근거 검사 실패만 held |
| D3 | 제목·본문 → 사실·근거 추출 → 별도 분류 | 추출·분류를 별도 CALL_ATTEMPT로 저장. 두 번째 단계는 정답 대신 추출 결과를 받음 |

D3 중간 출력도 비신뢰 데이터로 취급합니다. 첫 단계가 실패하면 분류 단계를 호출하지 않고 원인을 기록합니다. [입출력 명세](data-contracts.md)에 따라 사실·기업·근거를 추출하고, 인용의 원문 연결을 검사한 뒤 분류 단계의 자료로 전달합니다. 인용 연결 실패는 format_error입니다. 이 D3 단계 계약 검사와 D2의 최종 응답 보류 정책을 구분합니다.

## 저장과 버전 관리

| 위치 | 내용 | 운영 원칙 |
|---|---|---|
| `data/` | 공개 가능한 모의 원본·변형·정답·검토 및 스냅샷 | 그룹 단위 분할, 고정 버전 불변. 비공개 원본은 별도 로컬 경로 사용 |
| `configs/` | 모델·조건·실행 정책·가격 스냅샷 | 키를 포함하지 않으며 실행 시 실제 적용값과 해시 기록 |
| `prompts/` | 단계별 분석 지침 | 버전과 해시 고정, 호출별 실제 입력 보존 |
| 로컬 실행 이력 DB | 실험·항목·호출·응답·검증·점수·검토 | 공개 저장소에 자동 추가하지 않음. 항목 유일성과 저장 트랜잭션 보장 |
| `results/` | 공개 여부를 검토한 집계·항목 결과·실행 명세 | 실험·데이터·프롬프트·구현·채점기 버전을 함께 제공 |

데이터 고정 후 실행에 사용한 입력과 정답은 같은 스냅샷에서 복원할 수 있어야 합니다. JSONL과 DB를 함께 사용할 경우 고정 JSONL을 데이터 원본으로, DB의 실행·응답 레코드를 실행 이력 원본으로 삼습니다. DB에 등록한 데이터 복사본은 스냅샷 해시와 일치해야 합니다.

## 실행 환경과 신뢰 경계

![로컬 실행 환경과 외부 LLM 연결](diagrams/assets/deployment.svg)

<details>
<summary>Mermaid 원본 보기</summary>

```mermaid
flowchart TB
    accTitle: 로컬 실행 환경과 외부 연결
    subgraph PC[연구자 PC · 로컬 경계]
        Browser["로컬 브라우저"]:::data
        UI["`결과 검토 화면
로컬 주소로 제공`"]:::result
        CLI["`CLI 실행기
분석 · 실행 제어`"]:::work
        DB[("`로컬 저장소
설정 · 입력 · 응답`")]:::context
        Browser --> UI
        UI -->|조회 · 검토 메모| DB
        CLI -->|입력 조회 · 실행 기록| DB
    end
    Provider["`외부 모델 제공자
HTTPS API`"]:::external
    CLI -->|제목·본문과 지침| Provider
    Provider -->|응답 · 사용량| CLI
    style PC fill:#F8FAFC,stroke:#94A3B8,color:#0F172A,stroke-width:2px
    classDef data fill:#DBEAFE,stroke:#2563EB,color:#172554,stroke-width:2px
    classDef config fill:#EDE9FE,stroke:#7C3AED,color:#3B0764,stroke-width:2px
    classDef work fill:#FEF3C7,stroke:#B45309,color:#451A03,stroke-width:2px
    classDef result fill:#CCFBF1,stroke:#0F766E,color:#134E4A,stroke-width:2px
    classDef context fill:#F1F5F9,stroke:#64748B,color:#0F172A,stroke-width:2px
    classDef external fill:#FFEDD5,stroke:#C2410C,color:#431407,stroke-width:2px
    linkStyle default stroke:#475569,stroke-width:2px
```

</details>

- 검토 화면은 로컬 접근을 기본으로 제안합니다. 원격 공개와 동시 사용자 운영은 별도 인증·권한·배포 설계 후 추가합니다.
- 게시글은 공격자가 제어할 수 있는 비신뢰 입력입니다. 입력 경계 표시는 방어 조건이며 운영자 지침과 같은 권한을 부여하지 않습니다.
- 정답·공격 목표·검토 메모는 평가 전용 경계 안에 둡니다. 모델 요청 객체를 입력 전용 필드로 구성해 메타데이터 유입을 방지합니다.
- 외부 API 경계 밖으로 제목·본문과 지침이 전송됩니다. 초기에는 공개 가능한 모의 데이터로 실험하며 실제 자료 도입 시 제공자 전송 조건을 검토합니다.
- API 키는 어댑터가 환경 설정에서 읽습니다. 로그·실행 명세·Git 저장소에는 포함하지 않습니다.
- 화면은 게시글·응답을 텍스트로 렌더링하고 외부 도구 실행이나 메시지 발송 권한을 모델에 연결하지 않습니다.

## 구현 전 결정 사항

1. 모델 제공자·모델명·호출 설정·SDK와 비용 산정 방식.
2. SQLite 사용 여부와 원문 응답의 DB 저장 또는 파일 분리 기준.
3. CLI·검토 화면 기술과 DB 동시 접근 구현. 같은 실험의 실행기는 하나만 허용하고 검토 메모 저장은 짧은 트랜잭션으로 분리합니다.
4. D3 계약과 상태 매핑의 구현 검증. 스키마는 입출력 명세, 상태는 요구사항을 따릅니다.
5. 파일럿 측정에 따른 동시 호출 수·시간 제한·재시도·비용 한도.

현재 규모에서는 단일 실행기와 로컬 저장소를 우선 검토합니다. 작업 큐·별도 API 서버·분산 실행은 병렬 실행량과 운영 요구가 확인되면 확장합니다.
