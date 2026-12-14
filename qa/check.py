"""judicial-map 로컬 QA — 모바일/데스크톱 렌더링·지도 클릭·필터·검색·타임라인·콘솔오류
LD_LIBRARY_PATH=/workspace/.libs/libdir/usr/lib/x86_64-linux-gnu python3 qa/check.py
"""
import os, json, sys, time
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8777/"
OUT = "/workspace/judicial-map/qa/shots"
os.makedirs(OUT, exist_ok=True)
report = {"checks": [], "errors": [], "console": []}

DATA = json.load(open("/workspace/judicial-map/data/declarations.json", encoding="utf-8"))["items"]
TOTAL = len(DATA)
UNIV = sum(1 for i in DATA if i["category"] == "university")
LEGALORG = sum(1 for i in DATA if i["category"] in ("legal", "intlorg"))
GLOBAL = sum(1 for i in DATA if i["category"] in ("intlorg", "foreign"))
GYEONGBUK_UNIV = sum(1 for i in DATA if i["category"] == "university" and i["region"] == "경북")
AGG_TOTAL = json.load(open("/workspace/judicial-map/data/declarations.json", encoding="utf-8"))["regions"]["aggregate"]["total_universities"]
LINE_POINTS = json.load(open("/workspace/judicial-map/data/declarations.json", encoding="utf-8"))["trend"]["university_series"]
COURTS = len(json.load(open("/workspace/judicial-map/data/declarations.json", encoding="utf-8"))["courts"]["items"])
CROWS = json.load(open("/workspace/judicial-map/data/declarations.json", encoding="utf-8"))["courts"]["items"]
C_YES = sum(1 for r in CROWS if r["status"] == "표명")
C_NO = sum(1 for r in CROWS if r["status"] == "없음")
C_SOON = sum(1 for r in CROWS if r["status"] == "예정")
PAGE = 24


def check(name, cond, detail=""):
    report["checks"].append({"name": name, "ok": bool(cond), "detail": detail})
    print(("PASS " if cond else "FAIL ") + name + ((" — " + str(detail)) if detail else ""))
    return bool(cond)


def run(pw, label, viewport, dpr=2, full=False):
    br = pw.chromium.launch(args=["--disable-dev-shm-usage"])
    ctx = br.new_context(viewport=viewport, device_scale_factor=dpr, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:300]))
    pg.on("console", lambda m: errs.append("console " + m.type + ": " + m.text[:300]) if m.type in ("error", "warning") else None)
    pg.goto(BASE, wait_until="networkidle")
    pg.wait_for_function("document.documentElement.dataset.ready === '1'", timeout=15000)
    pg.wait_for_timeout(400)

    prefix = label
    pg.screenshot(path=f"{OUT}/{prefix}-01-top.png")

    total_cards = pg.locator(".card").count()
    check(f"[{label}] 첫 화면 카드 {PAGE}건", total_cards == PAGE, total_cards)
    result_line = pg.locator("#result-line").inner_text()
    check(f"[{label}] 결과 줄에 총 {TOTAL}건", str(TOTAL) in result_line, result_line)
    check(f"[{label}] 더 보기 버튼 표시", pg.locator("#more-wrap").is_visible())
    pg.locator("#more-btn").click()
    pg.wait_for_timeout(250)
    check(f"[{label}] 더 보기 → {PAGE*2}건", pg.locator(".card").count() == PAGE * 2, pg.locator(".card").count())
    kpi_total = pg.locator('.kpi[data-kpi="all"] .k-num').inner_text()
    check(f"[{label}] KPI 총계 {TOTAL}", str(TOTAL) in kpi_total, kpi_total)

    # 가로 오버플로
    ow = pg.evaluate("() => ({sw: document.documentElement.scrollWidth, iw: window.innerWidth})")
    check(f"[{label}] 가로 스크롤 없음", ow["sw"] <= ow["iw"] + 1, ow)

    # 지도 프로빈스/버블
    prov = pg.locator("#map-provinces path.province").count()
    bub = pg.locator("#map-bubbles .bubble").count()
    check(f"[{label}] 지도 17개 시도", prov == 17, prov)
    check(f"[{label}] 지도 버블 17개", bub == 17, bub)
    pg.locator("#map-section").scroll_into_view_if_needed()
    pg.wait_for_timeout(300)
    pg.screenshot(path=f"{OUT}/{prefix}-02-map.png")

    # 지도 클릭 → 지역 필터
    pg.locator('#map-bubbles .bubble').nth(0).click()
    pg.wait_for_timeout(350)
    region_txt = pg.locator("#panel-region h3").inner_text() if pg.locator("#panel-region h3").count() else ""
    region_cards = pg.locator(".card").count()
    check(f"[{label}] 지도 클릭 지역 필터", region_txt != "" and region_cards < 111, f"{region_txt} / {region_cards}건")
    check(f"[{label}] URL에 지역 반영", "region=" in pg.url, pg.url)
    pg.screenshot(path=f"{OUT}/{prefix}-03-region.png")
    # 해제
    pg.locator("#panel-back").click()
    pg.wait_for_timeout(300)
    check(f"[{label}] 지역 필터 해제", pg.locator(".card").count() == PAGE)

    # 지도 키보드 조작
    pg.locator("#map-bubbles .bubble").nth(16).focus()
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(300)
    kb_cards = pg.locator(".card").count()
    check(f"[{label}] 지도 키보드 선택", 0 < kb_cards <= PAGE, kb_cards)
    pg.locator("#panel-back").click()
    pg.wait_for_timeout(250)

    # 전국 집계 모드
    pg.locator("#map-mode-national").click()
    pg.wait_for_timeout(300)
    note = pg.locator("#map-note").inner_text()
    check(f"[{label}] 전국 집계 모드", str(AGG_TOTAL) in note, note[:60])
    pg.locator("#map-mode-archive").click()
    pg.wait_for_timeout(250)

    # 카테고리 필터
    pg.locator('.chip[data-cat="university"]').click()
    pg.wait_for_timeout(300)
    uni = pg.locator(".card").count()
    uni_line = pg.locator("#result-line").inner_text()
    check(f"[{label}] 대학 필터({UNIV}건 중 {PAGE} 표시)", uni == min(UNIV, PAGE) and str(UNIV) in uni_line, f"{uni} / {uni_line}")
    pg.screenshot(path=f"{OUT}/{prefix}-04-university.png")
    pg.locator('.chip[data-cat="all"]').click()
    pg.wait_for_timeout(250)

    # 검색
    pg.fill("#search", "부산")
    pg.wait_for_timeout(350)
    s = pg.locator(".card").count()
    check(f"[{label}] 검색 '부산'", 0 < s < 111, s)
    pg.fill("#search", "")
    pg.wait_for_timeout(250)

    # KPI 클릭 (법조·국제기구)
    pg.locator('.kpi[data-kpi="legalorg"]').click()
    pg.wait_for_timeout(300)
    lo = pg.locator(".card").count()
    check(f"[{label}] KPI 법조·국제기구 {LEGALORG}", lo == min(LEGALORG, PAGE), lo)
    pg.locator('.kpi[data-kpi="all"]').click()
    pg.wait_for_timeout(250)

    # 해외·국제기구 패널
    pg.locator("#tab-global").click()
    pg.wait_for_timeout(300)
    gl = pg.locator("#panel-global .mini-list li").count()
    check(f"[{label}] 해외·국제기구 패널 {GLOBAL}건", gl == GLOBAL, gl)
    pg.screenshot(path=f"{OUT}/{prefix}-05-global.png")
    pg.locator("#tab-region").click()
    pg.wait_for_timeout(200)

    # 타임라인/차트
    pg.locator("#timeline-section").scroll_into_view_if_needed()
    pg.wait_for_timeout(400)
    tl = pg.locator("#timeline li").count()
    check(f"[{label}] 타임라인 12개", tl == 12, tl)
    line_pts = pg.locator("#chart-line svg circle.dot").count()
    bars = pg.locator("#chart-bar svg rect.bar").count()
    check(f"[{label}] 라인차트 {len(LINE_POINTS)}포인트", line_pts == len(LINE_POINTS), line_pts)
    check(f"[{label}] 막대차트 4개", bars == 4, bars)
    legend_archive = pg.locator("#map-legend .legend-unit").inner_text()
    check(f"[{label}] 범례 단위(수록) '건'", legend_archive == "건", legend_archive)
    pg.locator("#map-mode-national").click()
    pg.wait_for_timeout(250)
    legend_national = pg.locator("#map-legend").inner_text()
    check(f"[{label}] 범례 단위(전국 집계) '개 대학'", "개 대학" in legend_national and "17+" in legend_national, legend_national)
    pg.locator("#map-mode-archive").click()
    pg.wait_for_timeout(200)
    pg.screenshot(path=f"{OUT}/{prefix}-06-timeline.png")

    # 법원별 판사회의 현황
    pg.locator("#court-section").scroll_into_view_if_needed()
    pg.wait_for_timeout(300)
    ct = pg.locator("#court-table .ct-row:not(.ct-head)").count()
    check(f"[{label}] 판사회의 표 {COURTS}행", ct == COURTS, ct)
    soon = pg.locator("#court-table .ct-row.is-soon").count()
    check(f"[{label}] 판사회의 예정 행 표시", soon >= 1, soon)
    # 판사회의 상단 칩 필터
    pg.locator('#court-summary button[data-court="표명"]').click()
    pg.wait_for_timeout(200)
    yes_rows = pg.locator("#court-table .ct-row:not(.ct-head)").count()
    check(f"[{label}] 칩 '입장 표명' 필터 {C_YES}행", yes_rows == C_YES, yes_rows)
    pg.locator('#court-summary button[data-court="예정"]').click()
    pg.wait_for_timeout(200)
    soon_rows = pg.locator("#court-table .ct-row:not(.ct-head)").count()
    check(f"[{label}] 칩 '예정' 필터 {C_SOON}행", soon_rows == C_SOON, soon_rows)
    pressed = pg.locator('#court-summary button[data-court="예정"]').get_attribute("aria-pressed")
    check(f"[{label}] 칩 aria-pressed 반영", pressed == "true", pressed)
    pg.screenshot(path=f"{OUT}/{prefix}-08-courts-filter.png")
    pg.locator('#court-summary button[data-court="all"]').click()
    pg.wait_for_timeout(200)
    check(f"[{label}] 칩 '전체' 복귀 {COURTS}행", pg.locator("#court-table .ct-row:not(.ct-head)").count() == COURTS)
    pg.screenshot(path=f"{OUT}/{prefix}-08-courts.png")

    # 목록 섹션
    pg.locator("#list-section").scroll_into_view_if_needed()
    pg.wait_for_timeout(300)
    pg.screenshot(path=f"{OUT}/{prefix}-07-list.png")

    # 전체 페이지
    if full:
        pg.screenshot(path=f"{OUT}/{prefix}-00-full.png", full_page=True)

    # 공유 버튼 (clipboard 권한 부여 후)
    ctx.grant_permissions(["clipboard-read", "clipboard-write"])
    pg.locator("#share-btn").click()
    pg.wait_for_timeout(400)
    pg.locator("#copy-summary").click()
    pg.wait_for_timeout(400)
    clip = pg.evaluate("() => navigator.clipboard.readText()")
    check(f"[{label}] 요약 문구 복사(수록 {TOTAL}건·판사회의 포함)",
          str(TOTAL) in clip and "법원별 판사회의" in clip, clip[:120])

    # 딥링크 상태 복원
    pg.goto(BASE + "?cat=university&region=%EA%B2%BD%EB%B6%81", wait_until="networkidle")
    pg.wait_for_function("document.documentElement.dataset.ready === '1'")
    pg.wait_for_timeout(300)
    dl = pg.locator(".card").count()
    check(f"[{label}] 딥링크 복원(대학+경북) {GYEONGBUK_UNIV}", dl == GYEONGBUK_UNIV, dl)

    check(f"[{label}] 콘솔/페이지 오류 0", len(errs) == 0, errs[:6])
    report["console"] += [f"[{label}] " + e for e in errs]
    br.close()


with sync_playwright() as pw:
    run(pw, "mobile", {"width": 390, "height": 844}, dpr=2, full=True)
    run(pw, "desktop", {"width": 1280, "height": 800}, dpr=1, full=True)

ok = all(c["ok"] for c in report["checks"])
print("\n=== RESULT:", "ALL PASS" if ok else "FAILURES", "===")
print(json.dumps({"failed": [c for c in report["checks"] if not c["ok"]], "console": report["console"]}, ensure_ascii=False, indent=2))
json.dump(report, open("/workspace/judicial-map/qa/report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
sys.exit(0 if ok else 1)
