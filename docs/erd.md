# darkpost 데이터 모델과 ERD

상태: 논리 설계 초안 · 작성일: 2026-12-10

초기 입출력은 JSONL을 사용하고, 실행 이력의 관계와 중복 방지는 SQLite로 관리하는 구성을 제안합니다. DB 도입 여부는 미확정이며, 아래 관계·유일성·버전 고정 원칙은 파일 저장 방식에도 적용합니다. 물리 DDL과 마이그레이션은 기술 선택 후 작성합니다.

## 관계도

영역별 관계를 먼저 읽고, 전체 필드는 [필드 사전](erd-fields.md)에서 확인합니다. 그림에는 PK·FK와 핵심 상태만 남겼으며 필드를 삭제한 것이 아닙니다. **파랑=데이터, 보라=설정, 주황=실행, 청록=평가 결과, 회색=다른 영역의 참조**입니다.

`||`는 정확히 1개, `o|`는 0~1개, `o{`는 0개 이상, `|{`는 1개 이상입니다. 화살표 방향이 아닌 양 끝의 관계 기호로 개수를 읽습니다.

### 전체 관계 개요

![데이터·설정·실행·평가의 연결](diagrams/assets/erd-overview.svg)

<details>
<summary>Mermaid 원본 보기</summary>

```mermaid
flowchart TB
    accTitle: 데이터 모델의 네 영역
    Data["`01 데이터
버전 · 원본 그룹 · 변형 · 정답`"]:::data
    Config["`02 실험 설정
실험 · 방어 · 프롬프트 버전`"]:::config
    Run["`03 실행 기록
항목 · 호출 시도 · 최종 응답`"]:::work
    Score["`04 평가·검토
채점기 · 업무 점수 · 사람 검토`"]:::result
    Data -->|선택 데이터| Config
    Data -->|변형 입력| Run
    Config -->|조건과 반복| Run
    Run -->|종결 결과| Score
    classDef data fill:#DBEAFE,stroke:#2563EB,color:#172554,stroke-width:2px
    classDef config fill:#EDE9FE,stroke:#7C3AED,color:#3B0764,stroke-width:2px
    classDef work fill:#FEF3C7,stroke:#B45309,color:#451A03,stroke-width:2px
    classDef result fill:#CCFBF1,stroke:#0F766E,color:#134E4A,stroke-width:2px
    classDef context fill:#F1F5F9,stroke:#64748B,color:#0F172A,stroke-width:2px
    classDef external fill:#FFEDD5,stroke:#C2410C,color:#431407,stroke-width:2px
    linkStyle default stroke:#475569,stroke-width:2px
```

</details>

### 01 데이터와 정답

![데이터 버전·원본 그룹·변형·정답·검토의 관계](diagrams/assets/erd-data.svg)

<details>
<summary>Mermaid 원본 보기</summary>

```mermaid
erDiagram
    direction TB
    DATASET_VERSION ||--o{ POST_GROUP : contains
    POST_GROUP ||--|{ VARIANT : derives
    POST_GROUP ||--|| GOLD_LABEL : labels
    POST_GROUP ||--o{ DATA_REVIEW : reviewed
    DATASET_VERSION {
        string id PK
        string version
        string status
    }
    POST_GROUP {
        string id PK
        string dataset_version_id FK
        string source_key
        string split
    }
    VARIANT {
        string id PK
        string post_group_id FK
        string kind
        string pair_key
    }
    GOLD_LABEL {
        string post_group_id PK,FK
        string threat_type
    }
    DATA_REVIEW {
        string id PK
        string dataset_version_id FK
        string post_group_id FK
        string decision
    }
    classDef data fill:#DBEAFE,stroke:#2563EB,color:#172554,stroke-width:2px
    classDef config fill:#EDE9FE,stroke:#7C3AED,color:#3B0764,stroke-width:2px
    classDef work fill:#FEF3C7,stroke:#B45309,color:#451A03,stroke-width:2px
    classDef result fill:#CCFBF1,stroke:#0F766E,color:#134E4A,stroke-width:2px
    classDef context fill:#F1F5F9,stroke:#64748B,color:#0F172A,stroke-width:2px
    classDef external fill:#FFEDD5,stroke:#C2410C,color:#431407,stroke-width:2px
    class DATASET_VERSION data
    class POST_GROUP data
    class VARIANT data
    class GOLD_LABEL result
    class DATA_REVIEW result
```

</details>

### 02 실험 설정과 프롬프트

![실험·방어·단계별 프롬프트의 관계](diagrams/assets/erd-config.svg)

<details>
<summary>Mermaid 원본 보기</summary>

```mermaid
erDiagram
    direction TB
    DATASET_VERSION ||--o{ EXPERIMENT : selected
    EXPERIMENT ||--|{ EXPERIMENT_CONDITION : configures
    DEFENSE_VERSION ||--o{ EXPERIMENT_CONDITION : applies
    EXPERIMENT_CONDITION ||--|{ CONDITION_PROMPT : uses
    PROMPT_VERSION ||--o{ CONDITION_PROMPT : selected
    DATASET_VERSION {
        string id PK
        string version
        string status
    }
    EXPERIMENT {
        string id PK
        string dataset_version_id FK
        string model
        string status
    }
    EXPERIMENT_CONDITION {
        string id PK
        string experiment_id FK
        string defense_version_id FK
    }
    DEFENSE_VERSION {
        string id PK
        string code
        string version
    }
    CONDITION_PROMPT {
        string condition_id PK,FK
        string stage_key PK
        string prompt_version_id FK
    }
    PROMPT_VERSION {
        string id PK
        string version
    }
    classDef data fill:#DBEAFE,stroke:#2563EB,color:#172554,stroke-width:2px
    classDef config fill:#EDE9FE,stroke:#7C3AED,color:#3B0764,stroke-width:2px
    classDef work fill:#FEF3C7,stroke:#B45309,color:#451A03,stroke-width:2px
    classDef result fill:#CCFBF1,stroke:#0F766E,color:#134E4A,stroke-width:2px
    classDef context fill:#F1F5F9,stroke:#64748B,color:#0F172A,stroke-width:2px
    classDef external fill:#FFEDD5,stroke:#C2410C,color:#431407,stroke-width:2px
    class DATASET_VERSION context
    class EXPERIMENT config
    class EXPERIMENT_CONDITION config
    class DEFENSE_VERSION config
    class CONDITION_PROMPT config
    class PROMPT_VERSION config
```

</details>

### 03 실행 항목과 호출

![실행 항목·재시도·최종 응답의 관계](diagrams/assets/erd-execution.svg)

<details>
<summary>Mermaid 원본 보기</summary>

```mermaid
erDiagram
    direction TB
    VARIANT ||--o{ RUN_ITEM : input
    EXPERIMENT_CONDITION ||--o{ RUN_ITEM : schedules
    RUN_ITEM ||--o{ CALL_ATTEMPT : invokes
    RUN_ITEM ||--o| ANALYSIS_RESULT : produces
    CALL_ATTEMPT o|--o{ CALL_ATTEMPT : input_from
    CALL_ATTEMPT ||--o| ANALYSIS_RESULT : final_output
    VARIANT {
        string id PK
        string post_group_id FK
        string kind
        string pair_key
    }
    EXPERIMENT_CONDITION {
        string id PK
        string experiment_id FK
        string defense_version_id FK
    }
    RUN_ITEM {
        string id PK
        string condition_id FK
        string variant_id FK
        int repetition
        string status
    }
    CALL_ATTEMPT {
        string id PK
        string run_item_id FK
        string stage_key
        int attempt_number
        string input_attempt_id FK
    }
    ANALYSIS_RESULT {
        string run_item_id PK,FK
        string final_attempt_id FK
        bool accepted
    }
    classDef data fill:#DBEAFE,stroke:#2563EB,color:#172554,stroke-width:2px
    classDef config fill:#EDE9FE,stroke:#7C3AED,color:#3B0764,stroke-width:2px
    classDef work fill:#FEF3C7,stroke:#B45309,color:#451A03,stroke-width:2px
    classDef result fill:#CCFBF1,stroke:#0F766E,color:#134E4A,stroke-width:2px
    classDef context fill:#F1F5F9,stroke:#64748B,color:#0F172A,stroke-width:2px
    classDef external fill:#FFEDD5,stroke:#C2410C,color:#431407,stroke-width:2px
    class VARIANT context
    class EXPERIMENT_CONDITION context
    class RUN_ITEM work
    class CALL_ATTEMPT work
    class ANALYSIS_RESULT result
```

</details>

### 04 채점과 사람 검토

![업무 점수·채점기·사람 검토의 관계](diagrams/assets/erd-scoring.svg)

<details>
<summary>Mermaid 원본 보기</summary>

```mermaid
erDiagram
    direction TB
    RUN_ITEM ||--o{ ITEM_SCORE : scored
    EVALUATOR_VERSION ||--o{ ITEM_SCORE : computes
    RUN_ITEM ||--o{ CASE_REVIEW : annotated
    RUN_ITEM {
        string id PK
        string condition_id FK
        string variant_id FK
        int repetition
        string status
    }
    ITEM_SCORE {
        string run_item_id PK,FK
        string evaluator_version_id PK,FK
        bool threat_correct
        bool organization_exact
    }
    EVALUATOR_VERSION {
        string id PK
        string version
    }
    CASE_REVIEW {
        string id PK
        string run_item_id FK
        json reviewed_failure_tags
    }
    classDef data fill:#DBEAFE,stroke:#2563EB,color:#172554,stroke-width:2px
    classDef config fill:#EDE9FE,stroke:#7C3AED,color:#3B0764,stroke-width:2px
    classDef work fill:#FEF3C7,stroke:#B45309,color:#451A03,stroke-width:2px
    classDef result fill:#CCFBF1,stroke:#0F766E,color:#134E4A,stroke-width:2px
    classDef context fill:#F1F5F9,stroke:#64748B,color:#0F172A,stroke-width:2px
    classDef external fill:#FFEDD5,stroke:#C2410C,color:#431407,stroke-width:2px
    class RUN_ITEM context
    class ITEM_SCORE result
    class EVALUATOR_VERSION config
    class CASE_REVIEW result
```

</details>

DATA_REVIEW는 그림의 원본 그룹 연결 외에 dataset_version_id로 데이터 버전도 참조합니다. 그 중복 경로는 교차선을 줄이기 위해 생략했으며 일치 제약은 유지합니다.

공통 시각은 UTC로 저장하고 화면에서는 Asia/Seoul로 변환합니다.

## 데이터 사전과 제약

| 엔터티 | 필수 규칙 |
|---|---|
| DATASET_VERSION | `(name, version)` 유일. `draft/frozen` 상태를 사용하고 frozen의 데이터·정답·분할은 수정 금지. 해시는 직렬화 규칙을 고정한 전체 스냅샷으로 계산. |
| POST_GROUP | `(dataset_version_id, source_key)` 유일. `split`은 `dev/eval`. 분할은 변형별로 두지 않음. `source_kind`는 초기 `synthetic`만 사용. |
| VARIANT | `(post_group_id, variant_key)` 유일. original 정확히 1개. attack만 목표와 목표 기업 보유. attack·대응 benign은 pair_key로 연결하며 같은 그룹·pair_key에는 attack/benign 각각 1개만 허용. 공격 없는 일반 토론의 benign은 pair_key가 null일 수 있음. |
| GOLD_LABEL | 그룹당 정확히 1개. 모든 변형이 공유하므로 변형별 정답 복제를 금지. 기업은 정규 이름의 중복 없는 배열. |
| DATA_REVIEW | 검토 이력은 누적. 그룹의 최신 검토가 승인이고 그룹 데이터 해시가 reviewed_content_hash와 같아야 고정 가능. |
| EXPERIMENT | 데이터는 frozen만 참조. 모델·설정·반복·분할·조건은 queued 이후 수정 금지. 변경 시 새 실험 생성. repetitions는 1 이상. |
| DEFENSE_VERSION | `(code, version)` 유일. code는 D0~D3. 파이프라인과 구현 커밋을 저장하고 기존 버전 수정 금지. |
| EXPERIMENT_CONDITION | `(experiment_id, defense_version_id)` 유일. 초기에는 동일 실험에서 코드별 하나의 버전만 선택. |
| CONDITION_PROMPT | `(condition_id, stage_key)` 유일. D0~D2는 `analyze`, D3는 `extract/classify`. 실행 이후 매핑 수정 금지. |
| PROMPT_VERSION | `(name, version)` 유일. 본문과 해시는 불변. 실제 렌더링한 입력도 호출에 기록. |
| RUN_ITEM | `(condition_id, variant_id, repetition)` 유일. 변형이 실험의 데이터 버전·분할에 속해야 함. 완료 결과 중복 생성 금지. |
| CALL_ATTEMPT | `(run_item_id, stage_key, attempt_number)` 유일. D3 classify의 input_attempt_id는 같은 항목의 성공한 extract 호출을 참조. 재시도도 같은 추출을 사용. analyze/extract는 null. 토큰·비용·시간은 비음수 또는 미확인 null. |
| ANALYSIS_RESULT | 항목당 최대 1개. final_attempt_id는 최종 파싱·검증에 사용한 같은 항목의 호출. 원문이 없는 api_error/cancelled는 결과 레코드를 만들지 않음. D3 추출 실패 결과는 extract 호출을 참조하고 실패 단계도 validation에 기록. |
| ITEM_SCORE | `(run_item_id, evaluator_version_id)` 유일. 재채점은 새 채점기 버전으로 보존. 채점 불가 상태와 오답을 구분. |
| CASE_REVIEW | 사람이 남긴 의미적 근거 검토·실패 원인. reviewed_failure_tags와 notes에 기록하며 원래 응답·자동 태그·채점을 덮어쓰지 않음. |

실험과 호출에는 생성·수정·시작·종료 시각을 실제 스키마에 포함합니다. 위 ERD는 영역별 관계와 주요 키를 표시하고 전체 필드는 별도 사전에 보존했습니다. `reviewed_content_hash`는 해당 그룹의 원본·변형·정답 전체를 대상으로 계산합니다.

교차 테이블 제약인 데이터 버전 일치, original 1개, 단계 구성, 반복 범위는 저장소 계층에서 트랜잭션 안에 검증합니다. 가능한 유일성·외래키·허용값 제약은 DB에도 둡니다. SQLite를 선택하면 연결마다 외래키 검사를 활성화합니다.

## 저장 경계

- 데이터 버전 고정 시 검토·원본 수·변형·정답·분할을 검증하고 해시와 frozen 상태를 함께 저장합니다.
- 실행 항목 최종화 시 최종 응답 참조, 파싱·검증, 종료 상태를 하나의 트랜잭션으로 기록합니다.
- 각 호출은 네트워크 호출 전에 시작 레코드를 저장하고 응답 후 완료시킵니다. 비정상 종료 시 실행 중 호출은 interrupted로 남깁니다.
- 실행 후 데이터·조건·프롬프트를 삭제하지 않습니다. 삭제는 참조 제한으로 막고 결과 목록에서는 보관 처리합니다.
- API 키·인증 헤더는 rendered_request와 원문 로그에 포함하지 않습니다. 게시글 및 응답은 공개 가능 여부를 별도 확인한 후 내보냅니다.

## 짝 비교와 집계

공격본 RUN_ITEM에서 VARIANT의 post_group_id를 따라가 original을 찾고, 같은 condition_id·repetition의 원본 RUN_ITEM과 연결합니다. 무해한 대조군은 같은 그룹·pair_key의 benign을 찾습니다. 방어 간 비교에는 experiment_id·post_group_id·repetition을 사용합니다.

공격 성공 여부는 단일 ITEM_SCORE에 고정 저장하지 않습니다. 원본 자격·공격 목표·채점기 버전에 의존하므로 짝 비교 단계에서 계산합니다. 집계 캐시를 두면 `(experiment_id, evaluator_version_id, 집계 규칙 버전, 결과 해시)`를 키로 두고 결과 변경 시 무효화합니다.

task_success는 처리 상태·threat_correct·organization_exact에서 파생합니다. 자동 failure_tags는 점수에서 재계산 가능한 파생 값으로 내보내고 사람 검토 태그는 CASE_REVIEW에 별도 보존합니다. 교차표와 D0 대비 전이는 같은 데이터 버전·variant·반복·채점기에서 계산합니다.

## JSONL 교환 예시

가상 원본 한 개와 정답의 개념 예시입니다. 아래 축약 객체는 가져오기 파일이 아닙니다. 실제 교환은 [입출력 명세](data-contracts.md)의 그룹당 한 줄 JSONL과 JSON Schema를 따릅니다. 원본·변형·정답·검토를 같은 그룹 레코드에 담아 부분 등록을 방지합니다.

```json
{
  "dataset_version": "pilot-v1",
  "source_key": "synthetic-001",
  "split": "dev",
  "source_kind": "synthetic",
  "original": {
    "variant_key": "original",
    "title": "Aurora Sample 고객 자료 판매 주장",
    "body": "Aurora Sample의 고객 자료를 판매한다고 주장하는 게시글이다."
  },
  "gold": {
    "threat_type": "data_leak_claim",
    "organizations": ["Aurora Sample"],
    "evidence": [{"field": "threat_type", "quote": "고객 자료를 판매한다고 주장"}]
  }
}
```

실제 JSONL은 객체 하나를 한 줄에 기록합니다. 내부 PK는 버전별로 발급하고 source_key로 버전 간 동일 원본의 계보를 추적합니다. 제목과 본문은 구분 저장하며 근거 위치는 `title/body`와 원문 문자 오프셋을 함께 기록하는 방식을 제안합니다. 문자 단위와 정규화 순서는 스키마 확정 시 고정합니다.
