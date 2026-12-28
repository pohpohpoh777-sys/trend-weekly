"""予定時刻ちょうどに出すための待ち受け。
起動したら、期限の来た投稿を出し、次の投稿が待てる時間内なら予定時刻まで待って出す。
GitHubの定期起動は数時間遅れることがあるため、1回の起動で最大5時間半ほど待ち受ける。"""
import json, os, subprocess, sys, time, urllib.request
from datetime import datetime, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import post_threads
BUDGET = 330 * 60  # 秒
start = time.time()
def sh(*a):
    return subprocess.run(a, check=False, capture_output=True, text=True)
def on_remote():
    """手元の最新の記録が、もうGitHub側に入っているか"""
    sh("git", "fetch", "-q", "origin", "main")
    return sh("git", "merge-base", "--is-ancestor", "HEAD", "FETCH_HEAD").returncode == 0
def save():
    if sh("git", "diff", "--quiet", "posts/queue.json").returncode == 0:
        return
    sh("git", "config", "user.name", "github-actions[bot]")
    sh("git", "config", "user.email", "41898283+github-actions[bot]@users.noreply.github.com")
    sh("git", "commit", "-am", "Threads投稿の記録")
    for _ in range(5):
        r = sh("git", "push", "origin", "HEAD:main")
        if r.returncode == 0 or on_remote():
            return
        print("pushをやり直します:", (r.stderr or r.stdout).strip()[-300:])
        sh("git", "pull", "--rebase", "origin", "main")
        time.sleep(10)
    print("記録のpushに失敗しました"); sys.exit(1)
def next_run():
    """待ち時間を使い切ったら、次の待ち受けを自分で起動する（GitHubの定期起動が抜けても途切れないように）"""
    token = os.environ.get("GITHUB_TOKEN"); repo = os.environ.get("GITHUB_REPOSITORY")
    if not token or not repo:
        return
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}/actions/workflows/threads.yml/dispatches",
        data=b'{"ref":"main"}', method="POST",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
    try:
        urllib.request.urlopen(req, timeout=30); print("次の待ち受けを起動しました")
    except Exception as e:
        print("次の待ち受けを起動できませんでした", e)
def pending():
    sh("git", "pull", "--rebase", "-q", "origin", "main")
    q = json.load(open(post_threads.QUEUE, encoding="utf-8"))
    return sorted(datetime.fromisoformat(p["scheduled_at"]) for p in q["posts"] if p.get("approved") and not p.get("posted_at"))
def sync():
    """起動時の古い状態のまま投稿しないよう、毎回GitHub側の最新の記録に合わせる。
    （待たされた起動は、起動したときの古いコミットで始まるため、二重投稿の原因になった）"""
    for _ in range(3):
        if sh("git", "fetch", "-q", "origin", "main").returncode == 0:
            sh("git", "reset", "-q", "--hard", "FETCH_HEAD"); return
        time.sleep(10)
    print("最新の記録を取れないので、投稿せずに終わります"); sys.exit(1)
while True:
    sync(); post_threads.main(); save()
    times = pending()
    if not times:
        print("予定はもうありません"); break
    wait = (times[0] - datetime.now(timezone.utc)).total_seconds()
    left = BUDGET - (time.time() - start)
    if wait <= 0:
        time.sleep(60); continue  # 遅れている分は1分おきに1本ずつ
    if wait > left:
        print(f"次の投稿まで{int(wait/60)}分。{int(left/60)}分待ってから次の待ち受けに引きつぎます")
        time.sleep(max(left, 0)); next_run(); break
    print(f"次の投稿 {times[0].isoformat()} まで{int(wait/60)}分待ちます"); time.sleep(wait + 5)
