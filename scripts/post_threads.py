"""posts/queue.json の中で、予定時刻を過ぎていて未投稿のものをThreadsに投稿する。
環境変数 THREADS_TOKEN が必要。投稿したものには posted_at と post_id を書き込む。"""
import json, os, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone
API = "https://graph.threads.net/v1.0"
QUEUE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "posts", "queue.json")
def call(path, params):
    data = urllib.parse.urlencode(params).encode()
    with urllib.request.urlopen(urllib.request.Request(f"{API}/{path}", data=data, method="POST"), timeout=60) as r:
        return json.load(r)
def main():
    q = json.load(open(QUEUE, encoding="utf-8"))
    now = datetime.now(timezone.utc)
    due = [p for p in q["posts"] if p.get("approved") and not p.get("posted_at") and datetime.fromisoformat(p["scheduled_at"]) <= now]
    if not due:
        print("投稿する予定はありません"); return
    token = os.environ.get("THREADS_TOKEN")
    if not token:
        print("THREADS_TOKEN がありません"); sys.exit(1)
    changed = False
    for p in q["posts"]:
        if p.get("posted_at") or not p.get("approved"):
            continue
        if datetime.fromisoformat(p["scheduled_at"]) > now:
            continue
        c = call("me/threads", {"media_type": "TEXT", "text": p["text"], "access_token": token})
        time.sleep(10)
        r = call("me/threads_publish", {"creation_id": c["id"], "access_token": token})
        p["posted_at"] = now.isoformat(); p["post_id"] = r.get("id"); changed = True
        if p.get("reply") and r.get("id"):
            time.sleep(30)
            c2 = call("me/threads", {"media_type": "TEXT", "text": p["reply"], "reply_to_id": r["id"], "access_token": token})
            time.sleep(10)
            r2 = call("me/threads_publish", {"creation_id": c2["id"], "access_token": token})
            p["reply_id"] = r2.get("id")
        print("posted", p["scheduled_at"])
        break  # 1回の起動で1本だけ
    if changed:
        json.dump(q, open(QUEUE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
if __name__ == "__main__":
    main()
