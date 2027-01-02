"""Threadsの数字（フォロワー数・投稿ごとのビュー等）を集めて表示する。トークンは表示しない。"""
import json, os, urllib.error, urllib.parse, urllib.request
API="https://graph.threads.net/v1.0"; T=os.environ["THREADS_TOKEN"]
def get(path, **p):
    p["access_token"]=T
    try:
        with urllib.request.urlopen(f"{API}/{path}?{urllib.parse.urlencode(p)}", timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        return {"error": e.code, "body": e.read()[:300].decode("utf-8","replace")}
out={"profile":get("me",fields="username,id"),"user_insights":get("me/threads_insights",metric="followers_count,views,likes,replies,reposts")}
q=json.load(open(os.path.join(os.path.dirname(__file__),"..","posts","queue.json"),encoding="utf-8"))
rows=[]
for p in q["posts"]:
    if p.get("post_id"):
        r=get(f"{p['post_id']}/insights",metric="views,likes,replies,reposts,quotes")
        m={d["name"]:d["values"][0]["value"] for d in r.get("data",[])} if "data" in r else r
        rows.append({"at":p["scheduled_at"][:16],"text":p["text"][:24].replace("\n"," "),**(m if isinstance(m,dict) else {})})
out["posts"]=rows
print("INSIGHTS_JSON_START"); print(json.dumps(out,ensure_ascii=False)); print("INSIGHTS_JSON_END")
