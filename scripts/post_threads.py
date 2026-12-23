"""posts/queue.json の中で、予定時刻を過ぎていて未投稿のものをThreadsに投稿する。
環境変数 THREADS_TOKEN が必要。投稿したものには posted_at と post_id を書き込む。"""
import json, os, sys, time, urllib.error, urllib.parse, urllib.request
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
    dels = [x for x in q.get("delete", []) if not x.get("deleted_at")]
    if not due and not dels:
        print("投稿する予定はありません"); return
    token = os.environ.get("THREADS_TOKEN")
    if not token:
        print("THREADS_TOKEN がありません"); sys.exit(1)
    changed = False
    for x in dels:
        req = urllib.request.Request(f"{API}/{x['post_id']}?access_token={urllib.parse.quote(token)}", method="DELETE")
        with urllib.request.urlopen(req, timeout=60) as r:
            print("deleted", x["post_id"], r.read()[:200])
        x["deleted_at"] = now.isoformat(); changed = True
    for p in q["posts"]:
        if p.get("posted_at") or not p.get("approved"):
            continue
        if datetime.fromisoformat(p["scheduled_at"]) > now:
            continue
        params = {"media_type": "TEXT", "text": p["text"], "access_token": token}
        if p.get("image_url"):
            params.update({"media_type": "IMAGE", "image_url": p["image_url"]})
        if p.get("topic_tag"):
            params["topic_tag"] = p["topic_tag"]
        try:
            c = call("me/threads", params)
            time.sleep(30 if p.get("image_url") else 10)
            r = call("me/threads_publish", {"creation_id": c["id"], "access_token": token})
        except urllib.error.HTTPError as err:
            if not p.get("image_url"):
                raise
            print("画像つきで失敗したので文字だけで投稿します", err)
            params.pop("image_url"); params["media_type"] = "TEXT"; p["image_failed"] = True
            c = call("me/threads", params)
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
