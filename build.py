"""issues/*.json から docs/ に静的サイトを作る。使い方: python3 build.py"""
import json, glob, html, os, shutil, sys
BASE = os.environ.get("SITE_URL", "https://pohpohpoh777-sys.github.io/trend-weekly")
SITE = "海外トレンド週報｜日本未上陸の売れ筋"
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "docs")
e = html.escape
CSS = """body{font-family:-apple-system,'Hiragino Sans','Noto Sans JP',sans-serif;margin:0;color:#1d2733;line-height:1.8;background:#f6f8fb}
header{background:#0F2A44;color:#fff;padding:18px 20px;border-top:6px solid #F2B134}header a{color:#fff;text-decoration:none;font-weight:bold}
main{max-width:760px;margin:0 auto;padding:20px}h1{font-size:1.6em;line-height:1.4}h2{border-left:6px solid #F2B134;padding-left:10px;margin-top:2em}
.card{background:#fff;border-radius:10px;padding:16px 20px;margin:16px 0;box-shadow:0 1px 3px rgba(0,0,0,.08)}
.tag{display:inline-block;background:#F2B134;color:#0F2A44;border-radius:6px;padding:0 8px;font-size:.85em;font-weight:bold}
dt{font-weight:bold;margin-top:.6em}dd{margin:0}.muted{color:#5b6b7b;font-size:.9em}footer{text-align:center;color:#5b6b7b;font-size:.85em;padding:30px}
a{color:#1f5fa8}"""
def page(title, desc, body, path):
    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{BASE}/{path}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{BASE}/header.png">
<link rel="stylesheet" href="{BASE}/style.css"></head><body><header><a href="{BASE}/">{e(SITE)}</a></header><main>{body}</main>
<footer>海外で伸び始めた商品を、日本で売られているか確かめて毎週お届けします。<br>食品・化粧品などを販売目的で輸入するには、届出や許可が要る場合があります。</footer></body></html>"""
def item_block(it, link=True):
    src = "".join(f'<li><a href="{e(u)}" rel="nofollow noopener" target="_blank">{e(n)}</a></li>' for n,u in it["sources"])
    note = f"<dt>注意点</dt><dd>{e(it['note'])}</dd>" if it["note"] else ""
    name = f'<a href="{BASE}/items/{it["slug"]}.html">{e(it["name"])}</a>' if link else e(it["name"])
    return f"""<div class="card"><span class="tag">{e(it['region'])}</span><h3>{name}</h3><dl>
<dt>何か</dt><dd>{e(it['what'])}</dd><dt>伸びている理由</dt><dd>{e(it['why'])}</dd><dt>海外の価格</dt><dd>{e(it['price'])}</dd>
<dt>日本での状況</dt><dd>{e(it['japan'])}</dd>{note}</dl><p class="muted">出典</p><ul class="muted">{src}</ul></div>"""
def main():
    issues = sorted((json.load(open(p, encoding="utf-8")) for p in glob.glob(os.path.join(ROOT,"issues","*.json"))), key=lambda x: x["date"], reverse=True)
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT,"issues")); os.makedirs(os.path.join(OUT,"items"))
    open(os.path.join(OUT,"style.css"),"w").write(CSS)
    if os.path.exists(os.path.join(ROOT,"header.png")): shutil.copy(os.path.join(ROOT,"header.png"), OUT)
    open(os.path.join(OUT,".nojekyll"),"w").close()
    urls=[""]
    for iss in issues:
        p=f"issues/{iss['date']}.html"; urls.append(p)
        skipped="".join(f"<li><b>{e(a)}：</b>{e(b)}</li>" for a,b in iss["skipped"])
        learned="".join(f"<p>{e(x)}</p>" for x in iss["learned"])
        body=f"""<p class="muted">第{iss['number']}号・{iss['date']}</p><h1>{e(iss['title'])}</h1><p>{e(iss['lead'])}</p><p class="muted">{e(iss['method'])}</p>
<h2>日本ではまだ買いにくい商品</h2>{''.join(item_block(i) for i in iss['items'])}
<h2>日本ですでに売られていたもの</h2><ul>{skipped}</ul><h2>今号でわかったこと</h2>{learned}"""
        open(os.path.join(OUT,p),"w").write(page(f"第{iss['number']}号 {iss['title']}｜{SITE}", iss["lead"][:110], body, p))
        for it in iss["items"]:
            ip=f"items/{it['slug']}.html"; urls.append(ip)
            b=f"""<p class="muted">第{iss['number']}号（{iss['date']}）より</p><h1>{e(it['name'])}は日本で買える？</h1>{item_block(it, link=False)}
<p><a href="{BASE}/{p}">第{iss['number']}号のほかの商品を見る</a></p>"""
            open(os.path.join(OUT,ip),"w").write(page(f"{it['name']}は日本で買える？日本未上陸の海外トレンド｜{SITE}", it["what"][:110], b, ip))
    lst="".join(f'<li><a href="{BASE}/issues/{i["date"]}.html">第{i["number"]}号（{i["date"]}）{e(i["title"])}</a></li>' for i in issues)
    home=f"""<h1>{e(SITE)}</h1><p>アメリカ、イギリス、韓国、中国で売れ始めた商品を毎週まとめています。楽天とAmazonで「日本ではまだ買いにくいか」を確かめてから載せます。物販・EC・副業の商品探しにどうぞ。毎週金曜更新。</p>
<h2>バックナンバー</h2><ul>{lst}</ul>"""
    open(os.path.join(OUT,"index.html"),"w").write(page(SITE, "海外で伸びているのに日本ではまだ買いにくい商品を、毎週日本語でまとめる週報です。", home, ""))
    sm="".join(f"<url><loc>{BASE}/{u}</loc></url>" for u in urls)
    open(os.path.join(OUT,"sitemap.xml"),"w").write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>')
    open(os.path.join(OUT,"robots.txt"),"w").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    print(f"built {len(urls)} pages")
if __name__=="__main__": main()
