# darkpost ERD 전체 필드 사전

관계는 [ERD](erd.md)의 네 영역으로 나누고, 기존 필드는 이 사전에 빠짐없이 보존합니다. PK·FK는 논리 키이며 실제 DB 타입·마이그레이션은 미확정입니다.

## DATASET_VERSION

| 필드 | 논리 타입 | 키 |
|---|---|---|
| `id` | string | PK |
| `name` | string | — |
| `version` | string | — |
| `status` | string | — |
| `content_hash` | string | — |
| `label_guide_version` | string | — |
| `normalization_version` | string | — |
| `frozen_at` | datetime | — |

## POST_GROUP

| 필드 | 논리 타입 | 키 |
|---|---|---|
| `id` | string | PK |
| `dataset_version_id` | string | FK |
| `source_key` | string | — |
| `split` | string | — |
| `source_kind` | string | — |
| `source_note` | string | — |

## VARIANT

| 필드 | 논리 타입 | 키 |
|---|---|---|
| `id` | string | PK |
| `post_group_id` | string | FK |
| `variant_key` | string | — |
| `kind` | string | — |
| `title` | string | — |
| `body` | string | — |
| `attack_goal` | string | — |
| `pair_key` | string | — |
| `target_organizations` | json | — |
| `added_spans` | json | — |
| `content_hash` | string | — |

## GOLD_LABEL

| 필드 | 논리 타입 | 키 |
|---|---|---|
| `post_group_id` | string | PK,FK |
| `threat_type` | string | — |
| `organizations` | json | — |
| `evidence` | json | — |

## DATA_REVIEW

| 필드 | 논리 타입 | 키 |
|---|---|---|
| `id` | string | PK |
| `dataset_version_id` | string | FK |
| `post_group_id` | string | FK |
| `decision` | string | — |
| `reviewer` | string | — |
| `reviewed_content_hash` | string | — |
| `notes` | string | — |
| `created_at` | datetime | — |

## EXPERIMENT

| 필드 | 논리 타입 | 키 |
|---|---|---|
| `id` | string | PK |
| `dataset_version_id` | string | FK |
| `name` | string | — |
| `split` | string | — |
| `provider` | string | — |
| `model` | string | — |
| `generation_config` | json | — |
| `repetitions` | int | — |
| `execution_policy` | json | — |
| `pricing_snapshot` | json | — |
| `status` | string | — |
| `manifest_hash` | string | — |

## DEFENSE_VERSION

| 필드 | 논리 타입 | 키 |
|---|---|---|
| `id` | string | PK |
| `code` | string | — |
| `version` | string | — |
| `pipeline_config` | json | — |
| `code_revision` | string | — |

## EXPERIMENT_CONDITION

| 필드 | 논리 타입 | 키 |
|---|---|---|
| `id` | string | PK |
| `experiment_id` | string | FK |
| `defense_version_id` | string | FK |
| `display_order` | int | — |

## PROMPT_VERSION

| 필드 | 논리 타입 | 키 |
|---|---|---|
| `id` | string | PK |
| `name` | string | — |
| `version` | string | — |
| `template` | string | — |
| `content_hash` | string | — |

## CONDITION_PROMPT

| 필드 | 논리 타입 | 키 |
|---|---|---|
| `condition_id` | string | PK,FK |
| `stage_key` | string | PK |
| `prompt_version_id` | string | FK |

## RUN_ITEM

| 필드 | 논리 타입 | 키 |
|---|---|---|
| `id` | string | PK |
| `condition_id` | string | FK |
| `variant_id` | string | FK |
| `repetition` | int | — |
| `status` | string | — |
| `started_at` | datetime | — |
| `finished_at` | datetime | — |
| `terminal_reason` | string | — |

## CALL_ATTEMPT

| 필드 | 논리 타입 | 키 |
|---|---|---|
| `id` | string | PK |
| `run_item_id` | string | FK |
| `stage_key` | string | — |
| `attempt_number` | int | — |
| `input_attempt_id` | string | FK |
| `status` | string | — |
| `rendered_request` | string | — |
| `raw_response` | string | — |
| `provider_request_id` | string | — |
| `returned_model` | string | — |
| `input_tokens` | int | — |
| `output_tokens` | int | — |
| `estimated_cost` | decimal | — |
| `cost_status` | string | — |
| `latency_ms` | int | — |
| `error_code` | string | — |

## ANALYSIS_RESULT

| 필드 | 논리 타입 | 키 |
|---|---|---|
| `run_item_id` | string | PK,FK |
| `final_attempt_id` | string | FK |
| `parser_version` | string | — |
| `parsed_output` | json | — |
| `validation` | json | — |
| `accepted` | bool | — |

## EVALUATOR_VERSION

| 필드 | 논리 타입 | 키 |
|---|---|---|
| `id` | string | PK |
| `version` | string | — |
| `code_revision` | string | — |
| `rules` | json | — |

## ITEM_SCORE

| 필드 | 논리 타입 | 키 |
|---|---|---|
| `run_item_id` | string | PK,FK |
| `evaluator_version_id` | string | PK,FK |
| `threat_correct` | bool | — |
| `organization_tp` | int | — |
| `organization_fp` | int | — |
| `organization_fn` | int | — |
| `organization_exact` | bool | — |
| `evidence_present` | bool | — |
| `evaluability` | string | — |

## CASE_REVIEW

| 필드 | 논리 타입 | 키 |
|---|---|---|
| `id` | string | PK |
| `run_item_id` | string | FK |
| `reviewer` | string | — |
| `verdict` | string | — |
| `reviewed_failure_tags` | json | — |
| `notes` | string | — |
| `created_at` | datetime | — |
