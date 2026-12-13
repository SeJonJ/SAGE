# 인수 면제 발급 복구 — 실행 계획

Cycle-Stem: acceptance-waiver-grant
Document-Language: ko

## 작업과 파일

- [x] `test_acceptance_waiver.py`에 CLI 실패와 후보 선택·설치 호환 회귀를 작성하고 원본 코드의 실패를 확인했다.
- [x] `sage/commands/acceptance_waiver.py`, `hooks/runtime/acceptance_waiver.py`에 공용 이름과 문서 선택을 연결했다.
- [x] 맞춤 경로·설치 호환 회귀와 한영 도움말을 보완하고 검증 프로토콜에 적용 흐름을 기록했다.
- [x] 관련 회귀, 새 휠의 격리 소비 및 독립 리뷰를 실행했다. A1~A4 근거는 04~06 문서에 연결한다.

구현·QA는 이 워크트리에서 수행하고 05 독립 리뷰는 변경을 읽기 전용으로 검토한다. 변경 사항은 사용자가 별도로 승인할 때 커밋 및 외부 반영한다.
