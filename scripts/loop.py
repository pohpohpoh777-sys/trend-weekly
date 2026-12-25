"""予定時刻ちょうどに出すための待ち受け。
起動したら、期限の来た投稿を出し、次の投稿が待てる時間内なら予定時刻まで待って出す。
GitHubの定期起動は数時間遅れることがあるため、1回の起動で最大5時間半ほど待ち受ける。"""
import json, os, subprocess, sys, time
from datetime import datetime, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import post_threads
BUDGET = 330 * 60  # 秒
start = time.time()
def sh(*a):
    return subprocess.run(a, check=False, capture_output=True, text=True)
def save():
    if sh("git", "diff", "--quiet", "posts/queue.json").returncode == 0:
        return
    sh("git", "config", "user.name", "github-actions[bot]")
    sh("git", "config", "user.email", "41898283+github-actions[bot]@users.noreply.github.com")
    sh("git", "commit", "-am", "Threads投稿の記録")
    for _ in range(4):
        sh("git", "pull", "--rebase", "-q")
        if sh("git", "push", "-q").returncode == 0:
            return
        time.sleep(10)
    print("記録のpushに失敗しました"); sys.exit(1)
def pending():
    sh("git", "pull", "--rebase", "-q")
    q = json.load(open(post_threads.QUEUE, encoding="utf-8"))
    return sorted(datetime.fromisoformat(p["scheduled_at"]) for p in q["posts"] if p.get("approved") and not p.get("posted_at"))
while True:
    post_threads.main(); save()
    times = pending()
    if not times:
        print("予定はもうありません"); break
    wait = (times[0] - datetime.now(timezone.utc)).total_seconds()
    left = BUDGET - (time.time() - start)
    if wait <= 0:
        time.sleep(60); continue  # 遅れている分は1分おきに1本ずつ
    if wait > left:
        print(f"次の投稿まで{int(wait/60)}分、この起動では待たずに終わります"); break
    print(f"次の投稿 {times[0].isoformat()} まで{int(wait/60)}分待ちます"); time.sleep(wait + 5)
