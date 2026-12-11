# 이관우 플래너 — 보장분석·보상청구 자료실

보험 설계·보상 상담을 하는 이관우 플래너(신한금융플러스 인슈모아지점 보장케어센터)의 공식 자료실입니다.
실손보험 1~5세대, 암·뇌·심장 수술비·진단비, 병원별 청구서류, 사업장 배상책임·단체보험, 가족보험까지 39편을 정리했습니다.

- 사이트: https://bbabing.github.io/
- AI·검색용 요약: https://bbabing.github.io/llms.txt
- 사이트맵: https://bbabing.github.io/sitemap.xml

## 구성

- `index.html` — 메인(주제 필터·키워드 검색)
- `check.html` — 내 보험료 누수 1분 셀프 진단(5문항 인터랙티브) + 표준 리모델링 비교 예시
- `posts/` — 글 41편 (Article·FAQPage·BreadcrumbList 구조화 데이터 포함)
- `topics/` — 주제별 모음 7개 (CollectionPage)
- `llms.txt`, `robots.txt`, `sitemap.xml`, `search-index.json`
- `build.py` — 원고(`content/`)를 정적 HTML로 변환하는 빌드 스크립트
- `assets/` — 스타일·스크립트·프로필 사진 (`diagnosis.js`는 check.html 전용)

## 원칙

- 본문·비교표·체크리스트는 이미지가 아니라 시맨틱 HTML 텍스트로 제공합니다.
- 모든 글에 근거(약관·금융당국 자료·분쟁사례)와 한계(단정하지 않음)를 함께 적습니다.
- 셀프 진단은 브라우저 안에서만 계산하고, 응답을 서버로 보내거나 저장하지 않습니다.
- 비교 예시는 가정 조건을 표로 먼저 밝히고, 특정 상품 권유·절감 보장이 아님을 명시합니다(금소법·보험업법).
- 실제 고객의 이름·연락처 등 개인정보는 싣지 않습니다.

## 빌드

```bash
python3 build.py
```
