import json, sys
from playwright.sync_api import sync_playwright
URL="https://v6h9r77gyn-star.github.io/Savejudge/"
OUT="/workspace/judicial-map/qa/shots"
res={}
with sync_playwright() as pw:
    for label,vp,dpr in (("mobile",{"width":390,"height":844},2),("desktop",{"width":1280,"height":800},1)):
        br=pw.chromium.launch(args=["--disable-dev-shm-usage"])
        ctx=br.new_context(viewport=vp, device_scale_factor=dpr, locale="ko-KR")
        pg=ctx.new_page(); errs=[]
        pg.on("pageerror", lambda e: errs.append("pageerror: "+str(e)[:200]))
        pg.on("console", lambda m: errs.append("console "+m.type+": "+m.text[:200]) if m.type in ("error","warning") else None)
        pg.goto(URL, wait_until="networkidle")
        pg.wait_for_function("document.documentElement.dataset.ready === '1'", timeout=20000)
        pg.wait_for_timeout(500)
        r={
          "kpi_total": pg.locator('.kpi[data-kpi="all"] .k-num').inner_text(),
          "asof": pg.locator('#meta-asof').inner_text(),
          "result": pg.locator('#result-line').inner_text(),
          "chart_points": pg.locator('#chart-line svg circle.dot').count(),
          "legend": pg.locator('#map-legend').inner_text().replace('\n',' '),
        }
        pg.locator("#map-mode-national").click(); pg.wait_for_timeout(400)
        r["legend_national"]=pg.locator('#map-legend').inner_text().replace('\n',' ')
        r["note_national"]=pg.locator('#map-note').inner_text()
        pg.locator("#map-section").scroll_into_view_if_needed(); pg.wait_for_timeout(300)
        pg.screenshot(path=f"{OUT}/live-{label}-national-03.png")
        pg.locator("#map-mode-archive").click(); pg.wait_for_timeout(200)
        pg.locator("#timeline-section").scroll_into_view_if_needed(); pg.wait_for_timeout(300)
        pg.screenshot(path=f"{OUT}/live-{label}-timeline-03.png")
        r["chart_foot"]=pg.locator("#chart-line-foot").inner_text()
        r["errors"]=errs
        res[label]=r
        br.close()
print(json.dumps(res, ensure_ascii=False, indent=1))
