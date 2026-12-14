"""마지막 라운드 추가 항목(언론 시평·칼럼, 판사회의 예정 행) 화면 확인용 스크린샷."""
from playwright.sync_api import sync_playwright
import os

OUT = "/workspace/judicial-map/qa/shots"
os.makedirs(OUT, exist_ok=True)

with sync_playwright() as pw:
    br = pw.chromium.launch(args=["--disable-dev-shm-usage"])
    ctx = br.new_context(viewport={"width": 1280, "height": 800}, device_scale_factor=1, locale="ko-KR")
    pg = ctx.new_page()
    pg.goto("http://127.0.0.1:8777/?cat=media", wait_until="networkidle")
    pg.wait_for_function("document.documentElement.dataset.ready === '1'")
    pg.wait_for_timeout(500)
    for cid in ["m-joongang-1215-2", "m-segye-1215"]:
        loc = pg.locator(f"#card-{cid}")
        if loc.count():
            loc.scroll_into_view_if_needed()
            pg.wait_for_timeout(300)
            loc.screenshot(path=f"{OUT}/last-{cid}.png")
            print("shot", cid)
        else:
            print("missing", cid)
    pg.goto("http://127.0.0.1:8777/", wait_until="networkidle")
    pg.wait_for_function("document.documentElement.dataset.ready === '1'")
    pg.wait_for_timeout(400)
    pg.locator("#court-section").scroll_into_view_if_needed()
    pg.wait_for_timeout(400)
    pg.screenshot(path=f"{OUT}/last-courts.png")
    print("shot courts")
    br.close()
