import base64, sys
from playwright.sync_api import sync_playwright
D='/private/tmp/claude-501/s/907331862244/scratchpad/'
img=base64.b64encode(open(D+'art/story_01.png','rb').read()).decode()
css=open(D+'font_faces.css').read()
W,H=1213,630   # inside the 8px white border of the 1229x646 card
html=f"""<!doctype html><html><head><meta charset=utf-8><style>{css}
html,body{{margin:0}} .c{{position:relative;width:{W}px;height:{H}px;overflow:hidden;
 background:url(data:image/png;base64,{img}) center/cover no-repeat}}
.t{{position:absolute;left:0;right:0;top:34px;text-align:center;font-family:'Baloo 2';font-weight:800;font-size:118px;line-height:1;
 color:#8E4FE8;-webkit-text-stroke:14px #FFFFFF;paint-order:stroke fill;letter-spacing:1px;
 text-shadow:0 9px 0 #5B2BB0, 0 14px 18px rgba(40,10,90,.35);transform:rotate(-2deg)}}
</style></head><body><div class=c><div class=t>टूटा गमला</div></div></body></html>"""
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome"); pg=b.new_page(viewport={'width':W,'height':H},device_scale_factor=2)
    pg.set_content(html); pg.wait_for_timeout(800)
    pg.screenshot(path=D+'art/title_page.png'); b.close()
