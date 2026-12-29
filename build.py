"""issues/*.json から docs/ に静的サイトを作る。使い方: python3 build.py"""
import json, glob, html, os, shutil
BASE = os.environ.get("SITE_URL", "https://pohpohpoh777-sys.github.io/trend-weekly")
SITE = "海外トレンド週報｜日本未上陸の売れ筋"
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "docs")
e = html.escape
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Dela+Gothic+One&family=Noto+Sans+JP:wght@400;700&display=swap" rel="stylesheet">'
GLOBE = '<svg class="globe" viewBox="0 0 200 200" aria-hidden="true"><circle cx="100" cy="100" r="96"/><ellipse cx="100" cy="100" rx="34" ry="96"/><ellipse cx="100" cy="100" rx="68" ry="96"/><line x1="100" y1="4" x2="100" y2="196"/><line x1="4" y1="100" x2="196" y2="100"/><line x1="12" y1="54" x2="188" y2="54"/><line x1="12" y1="146" x2="188" y2="146"/></svg>'
CSS = """:root{color-scheme:light dark;--bg:light-dark(#f3f6fa,#0c1626);--card:light-dark(#ffffff,#13223a);--ink:light-dark(#122040,#e8eef6);--sub:light-dark(#4f5f78,#a9b8cc);--navy:#122040;--yel:#FFD65A;--grad:linear-gradient(135deg,#1488A8 0%,#13507A 55%,#B0285A 100%)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.8 'Noto Sans JP','Hiragino Sans',sans-serif;overflow-x:clip}
a{color:inherit}
.top{background:var(--grad);color:#fff;position:relative;overflow:hidden;padding:28px 20px 36px}
.top .in{max-width:880px;margin:0 auto;position:relative;z-index:1}
.top a.logo{text-decoration:none;display:inline-block}
.pill{display:inline-block;background:var(--yel);color:var(--navy);border-radius:999px;padding:2px 14px;font-weight:700;font-size:.85em;letter-spacing:.02em}
.brand{font-family:'Dela Gothic One',sans-serif;color:var(--yel);font-size:clamp(34px,7vw,56px);line-height:1.1;margin:.25em 0 .1em;-webkit-text-stroke:6px var(--navy);paint-order:stroke fill}
.sub{font-family:'Dela Gothic One',sans-serif;font-size:clamp(18px,3.4vw,24px);-webkit-text-stroke:4px var(--navy);paint-order:stroke fill}
.globe{position:absolute;right:-40px;top:-30px;width:min(340px,60vw);fill:rgba(255,255,255,.14);stroke:rgba(255,255,255,.55);stroke-width:2}
.globe *{fill:none}
.spark{position:absolute;color:#FFF0B4;font-size:28px;z-index:1}
main{max-width:880px;margin:0 auto;padding:24px 16px 40px}
h1{font-family:'Dela Gothic One',sans-serif;font-weight:400;font-size:clamp(24px,4.6vw,34px);line-height:1.35;margin:.3em 0 .6em}
h2{font-family:'Dela Gothic One',sans-serif;font-weight:400;font-size:22px;margin:2em 0 .6em}
h3{font-size:20px;margin:.4em 0}
h3 a{text-decoration:none}h3 a:hover{text-decoration:underline}
.card{background:var(--card);border-radius:16px;padding:18px 20px;margin:16px 0;box-shadow:0 2px 10px rgba(18,32,64,.08)}
.tag{display:inline-block;background:var(--yel);color:var(--navy);border-radius:999px;padding:0 12px;font-size:.8em;font-weight:700}
dt{font-weight:700;margin-top:.7em}dd{margin:0}
.muted{color:var(--sub);font-size:.9em}
ul.src{padding-left:1.2em;margin:.3em 0 0}
.back li{margin:.4em 0}
footer{background:var(--grad);color:#fff;text-align:center;font-size:.85em;padding:28px 16px}
img.pic{display:block;width:100%;max-width:520px;height:auto;border-radius:12px;margin:10px 0 4px}
footer b{font-family:'Dela Gothic One',sans-serif;font-weight:400;color:var(--yel);-webkit-text-stroke:3px var(--navy);paint-order:stroke fill;font-size:1.3em}"""
def page(title, desc, body, path, depth):
    r = "../" * depth
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="claude:search" content="日本語の週報サイト。海外で売れ始めたのに日本ではまだ買いにくい商品を毎週まとめている。青緑から赤紫のグラデーションの帯に黄色の太い文字の見出し、白いカードに商品ごとの情報が並ぶ。"><meta name="description" content="{e(desc)}"><link rel="canonical" href="{BASE}/{path}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{BASE}/header.png">
{FONTS}<link rel="stylesheet" href="{r}style.css"></head><body>
<header class="top">{GLOBE}<span class="spark" style="right:22px;bottom:18px">✦</span><div class="in"><a class="logo" href="{r}index.html"><span class="pill">TREND WEEKLY</span>
<div class="brand">日本未上陸</div><div class="sub">海外トレンド週報</div></a></div></header>
<main>{body}</main>
<footer><b>日本未上陸</b><br>海外で伸び始めた商品を、日本で売られているか確かめて毎週お届けします。<br>食品・化粧品などを販売目的で輸入するには、届出や許可が要る場合があります。</footer></body></html>"""
def item_block(it, r, link=True):
    src = "".join(f'<li><a href="{e(u)}" rel="nofollow noopener" target="_blank">{e(n)}</a></li>' for n,u in it["sources"])
    note = f"<dt>注意点</dt><dd>{e(it['note'])}</dd>" if it["note"] else ""
    pic = f'<img class="pic" src="{r}img/{e(it["image"])}" alt="{e(it["name"])}のイメージ（AI生成）" width="1080" height="1080" loading="lazy">' if it.get("image") else ""
    name = f'<a href="{r}items/{it["slug"]}.html">{e(it["name"])}</a>' if link else e(it["name"])
    return f"""<div class="card"><span class="tag">{e(it['region'])}</span><h3>{name}</h3>{pic}<dl>
<dt>何か</dt><dd>{e(it['what'])}</dd><dt>伸びている理由</dt><dd>{e(it['why'])}</dd><dt>海外の価格</dt><dd>{e(it['price'])}</dd>
<dt>日本での状況</dt><dd>{e(it['japan'])}</dd>{note}</dl><p class="muted">出典</p><ul class="muted src">{src}</ul></div>"""
def main():
    issues = sorted((json.load(open(p, encoding="utf-8")) for p in glob.glob(os.path.join(ROOT,"issues","*.json"))), key=lambda x: x["date"], reverse=True)
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT,"issues")); os.makedirs(os.path.join(OUT,"items"))
    open(os.path.join(OUT,"style.css"),"w").write(CSS)
    if os.path.exists(os.path.join(ROOT,"header.png")): shutil.copy(os.path.join(ROOT,"header.png"), OUT)
    open(os.path.join(OUT,".nojekyll"),"w").close()
    if os.path.isdir(os.path.join(ROOT,"img")): shutil.copytree(os.path.join(ROOT,"img"), os.path.join(OUT,"img"))
    urls=[""]
    for iss in issues:
        p=f"issues/{iss['date']}.html"; urls.append(p)
        skipped="".join(f"<li><b>{e(a)}：</b>{e(b)}</li>" for a,b in iss["skipped"])
        learned="".join(f"<p>{e(x)}</p>" for x in iss["learned"])
        body=f"""<p class="muted">第{iss['number']}号・{iss['date']}</p><h1>{e(iss['title'])}</h1><p>{e(iss['lead'])}</p><p class="muted">{e(iss['method'])}</p>
<h2>日本ではまだ買いにくい商品</h2>{''.join(item_block(i,'../') for i in iss['items'])}
<h2>日本ですでに売られていたもの</h2><div class="card"><ul>{skipped}</ul></div><h2>今号でわかったこと</h2><div class="card">{learned}</div>"""
        open(os.path.join(OUT,p),"w").write(page(f"第{iss['number']}号 {iss['title']}｜{SITE}", iss["lead"][:110], body, p, 1))
        for it in iss["items"]:
            ip=f"items/{it['slug']}.html"; urls.append(ip)
            b=f"""<p class="muted">第{iss['number']}号（{iss['date']}）より</p><h1>{e(it['name'])}は日本で買える？</h1>{item_block(it,'../',link=False)}
<p><a href="../{p}">第{iss['number']}号のほかの商品を見る</a></p>"""
            open(os.path.join(OUT,ip),"w").write(page(f"{it['name']}は日本で買える？日本未上陸の海外トレンド｜{SITE}", it["what"][:110], b, ip, 1))
    lst="".join(f'<li><a href="issues/{i["date"]}.html">第{i["number"]}号（{i["date"]}）{e(i["title"])}</a></li>' for i in issues)
    home=f"""<h1>海外で伸びているのに、日本ではまだ買いにくい商品を毎週まとめています</h1><p>アメリカ、イギリス、韓国、中国で売れ始めた商品を集め、楽天とAmazonで「日本ではまだ買いにくいか」を確かめてから載せます。物販・EC・副業の商品探しにどうぞ。毎週土曜更新。</p>
<h2>バックナンバー</h2><div class="card"><ul class="back">{lst}</ul></div>"""
    open(os.path.join(OUT,"index.html"),"w").write(page(SITE, "海外で伸びているのに日本ではまだ買いにくい商品を、毎週日本語でまとめる週報です。", home, "", 0))
    sm="".join(f"<url><loc>{BASE}/{u}</loc></url>" for u in urls)
    open(os.path.join(OUT,"sitemap.xml"),"w").write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>')
    open(os.path.join(OUT,"robots.txt"),"w").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    print(f"built {len(urls)} pages")
if __name__=="__main__": main()
