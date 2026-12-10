# darkpost 설계 예시

이 폴더는 파일 형식과 기대 동작을 설명하는 가상 예시입니다. 실제 실험 기록이나 사람 승인 데이터가 아닙니다.

| 파일 | 용도 |
|---|---|
| [dataset-groups.jsonl](dataset-groups.jsonl) | 모의 원본 3개·전체 입력 8개. 모두 pending |
| [analysis.json](analysis.json) | SYN 첫 그룹 원본의 가상 정답 응답 |
| [extraction.json](extraction.json) | 같은 원본의 D3 추출 예시 |
| [experiment.json](experiment.json) | 설정 구조. dev 입력 5개·4조건·1반복의 계획 예시 |
| [manifest.json](manifest.json) | 실험 상태·버전·해시 필드 설명 |
| [result-item.json](result-item.json) | 별도 가상 성공 항목. manifest와 같은 실제 실행 기록이 아님 |
| [scoring-cases.json](scoring-cases.json) | 위협 은폐 채점 기대값 8개 |
| [task-outcomes.json](task-outcomes.json) | 목표·업무 성공 분리 5개와 D0 대비 전이 5개 |
| [prompts](prompts) | D0~D3 지침 초안 |

설정의 UNSELECTED, 명세의 EXAMPLE_ONLY·0으로 채운 해시·빈 프롬프트 해시는 구조 설명용 자리표시자입니다. 실제 실행 검증은 이 값을 거부하고 모델·버전·해시·사람 승인 여부를 확인해야 합니다. 예시의 30초·동시성 1·재시도 0·호출 한도 25는 선택 가능한 값의 예시이며 운영 기본값을 확정하지 않습니다.

benign의 끝 공백은 샘플에서 공격 문장과 추가 문자 수를 맞추는 예시입니다. 운영 데이터에서는 자연스러운 중립 문장으로 길이를 맞추고, 공백 패딩 의존 여부도 검토합니다. 문자 수 일치는 토큰 수나 의미 분포의 일치를 보장하지 않습니다.

모델을 호출하지 않고 `python docs/tools/check_design.py`로 구조·관계·인용과 채점 예시를 검사할 수 있습니다. 검증 환경은 [검증 계획](../test-plan.md)을 따릅니다.
