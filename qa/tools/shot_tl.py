from playwright.sync_api import sync_playwright
BASE="http://127.0.0.1:8777/"
OUT="/workspace/judicial-map/qa/shots"
with sync_playwright() as pw:
    for label,vp,dpr in (("mobile",{"width":390,"height":844},2),("desktop",{"width":1280,"height":800},1)):
        br=pw.chromium.launch(args=["--disable-dev-shm-usage"])
        ctx=br.new_context(viewport=vp, device_scale_factor=dpr, locale="ko-KR")
        pg=ctx.new_page(); pg.goto(BASE, wait_until="networkidle")
        pg.wait_for_function("document.documentElement.dataset.ready === '1'")
        pg.wait_for_timeout(400)
        pg.locator("#chart-line").scroll_into_view_if_needed(); pg.wait_for_timeout(300)
        pg.locator("#chart-line").screenshot(path=f"{OUT}/{label}-10-line.png")
        print(label, "labels:", pg.locator("#chart-line svg text.lbl").all_inner_texts()[:16])
        br.close()
