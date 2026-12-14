# 조희대 대법원장 탄핵 반대·우려 의견 지도

공개 보도와 공식 성명을 기준으로, 조희대 대법원장 탄핵소추에 대한 **반대·비판·우려** 입장을
지역·분야·시간순으로 정리한 정적 웹 아카이브입니다. 로그인 없이 링크로 바로 볼 수 있습니다.

- 기준 시점: 2026년 12월 15일 02:00 (KST)
- 수록: 230건 (대학 134 · 고교·중등 8 · 법조 36 · 시민단체 19 · 국내 언론 21 · 외신 6 · 국제기구 6)
- 함께 수록: 법원별 판사회의 현황 22건(입장 표명 11 · 입장 없음 4 · 예정 7)
- 찬성 입장과 중립 보도는 수록하지 않았습니다. 전체 여론 분포를 보여주는 자료가 아닙니다.

### 대학 항목의 출처

대학 항목은 [대학시국선언지도](https://desinger-leejunwon.github.io/campus-declaration-map-2026/)(campus-declaration-map-2026)가
2026-12-15 00:00에 공개한 집계 가운데 **‘탄핵소추 비판과 우려’로 분류된 선언만** 골라 대학별로 정리했습니다.
같은 집계의 ‘탄핵소추 지지’·‘그 밖의 입장’ 표명은 넣지 않았습니다. 집계에 없는 대학은 언론 보도로
확인된 것만 추가했습니다. 각 항목의 요지·출처 URL은 집계가 원문으로 연결한 게시물·보도 링크이고,
`note`에 집계 기준을 적었습니다. 발표일이 보도로 확인되지 않은 대학 항목은 집계의 게시 일시를 `date`로
넣고, `note`에 “게시 12.11 23:04 · 대학시국선언지도 집계 기준.”처럼 근거를 남겼습니다.

## 구조

```
judicial-map/
├── index.html               화면 골격
├── assets/
│   ├── style.css            스타일 (모바일 390 / 데스크톱 1280 대응)
│   ├── app.js               지도·필터·검색·차트·목록 렌더링
│   └── korea-geo.js         시·도 SVG 경로 (GeoJSON에서 생성)
├── data/
│   └── declarations.json    모든 수록 항목 + 집계·추이 데이터
├── build/                   지도 생성 스크립트(make_map.py)와 원본 GeoJSON
├── data-src/                확충 스크립트(build_items.py) — 집계 원자료는 저장소에 넣지 않았습니다
└── qa/                      Playwright 검증 스크립트와 스크린샷
```

## 데이터 갱신

`data/declarations.json`의 `items` 배열에 항목을 추가하면 건수·지도·목록·타임라인이 자동 반영됩니다.

```json
{
  "id": "u-example",
  "name": "○○대학교",
  "category": "university",        // university | school | legal | civic | media | foreign | intlorg
  "issuer": "총학생회",
  "type": "시국선언",
  "region": "서울",                // 서울 부산 대구 인천 광주 대전 울산 세종 경기 강원 충북 충남 전북 전남 경북 경남 제주 전국 해외
  "date": "2026-12-15",            // 모르면 null
  "summary": "한두 문장 요지",
  "quote": "보도에 실린 인용 (선택)",
  "note": "유의 사항 (선택)",
  "source": { "outlet": "언론사", "title": "기사 제목", "date": "2026-12-15", "url": "https://…" }
}
```

집계 수치(대학 시국선언 누적, 일자별 학생회 성명)는 `trend`, 전국 대학 집계 참고값은
`regions.aggregate`, 서명·청원은 `petitions`에 있습니다. 모두 출처 URL을 함께 적어 두었습니다.

법원별 판사회의는 `courts.items`에 날짜·법원·결과(`표명` | `없음` | `예정`)·내용·출처로 정리되어
화면의 ‘법원별 판사회의 현황’ 표에 그대로 그려집니다. 표 위의 칩(`전체` · `입장 표명` · `입장 없음` · `예정`)을
누르면 그 결과의 회의만 볼 수 있고, 칩을 다시 `전체`로 누르면 모두 표시됩니다.
화면 오른쪽 위 ‘요약 문구 복사’ 버튼은
현재 필터 기준의 건수·최근 발표·판사회의 집계를 공유용 텍스트로 복사합니다.

## 로컬 확인

```bash
cd judicial-map
python3 -m http.server 8777
# http://127.0.0.1:8777/
```

데이터 무결성 점검과 Playwright 검증:

```bash
python3 qa/validate_data.py
LD_LIBRARY_PATH=/workspace/.libs/libdir/usr/lib/x86_64-linux-gnu python3 qa/check.py
```

모바일(390×844)과 데스크톱(1280×800)에서 지도 클릭·카테고리 필터·검색·타임라인·차트·
판사회의 표·요약 문구 복사·콘솔 오류 0건을 확인하고 `qa/shots/`에 스크린샷을 남깁니다.

## GitHub Pages 배포

**방법 A (권장, 자동 배포)** — 이 폴더에 `.github/workflows/pages.yml`이 포함되어 있습니다.

1. 저장소를 만들고 이 폴더의 내용을 올립니다. (`index.html`이 루트)
2. Settings → Pages → Source를 **GitHub Actions**로 지정합니다.
3. `main`에 푸시하면 `data/declarations.json` 검증 후 자동 배포됩니다.

**방법 B (수동)** — Settings → Pages → Source를 `Deploy from a branch` → `main` / `/ (root)`로 지정합니다.
빌드 과정이 없으므로 어느 쪽이든 `https://<계정>.github.io/<저장소>/` 로 바로 열립니다.

## 지도 데이터

시·도 경계는 `southkorea/southkorea-maps`(KOSTAT 2013, simplified) GeoJSON을
`build/make_map.py`로 SVG 경로로 변환해 사용했습니다. 지도 색은 수록 건수,
숫자는 시·도별 건수입니다. `전국`·`해외`로 분류된 항목은 지도에 표시되지 않습니다.

## 한계

- 기관의 성명이 그 기관 구성원 전체의 의견을 뜻하지는 않습니다.
- 일부 항목은 발표 일자가 확인되지 않아 `date: null`로 두었습니다.
- 외신은 탄핵 반대 성명을 낸 것이 아니라 사법부 독립 우려를 집중 보도한 경우가 많습니다.
- 집계 수치는 집계 기관과 기준이 달라 시점 간 단순 비교에 주의해야 합니다.
