import re, urllib.request, html, json, os
base = "https://dev.epicgames.com"
seeds = ["/documentation/metahuman/metahuman-creator-in-unreal-engine", "/documentation/metahuman/metahuman-animator-in-unreal-engine", "/documentation/metahuman/whats-new"]
seen, queue = set(), [(s, 0) for s in seeds]
os.makedirs("pages", exist_ok=True)
def get(u):
    r = urllib.request.Request(base + u, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(r, timeout=30).read().decode("utf-8", "replace")
while queue and len(seen) < 140:
    u, d = queue.pop(0)
    if u in seen: continue
    seen.add(u)
    try: h = get(u)
    except Exception as e: print("ERR", u, e); continue
    m = re.search(r'<div[^>]*class="[^"]*(content|article)[^"]*"[^>]*>(.*)', h, re.S)
    body = re.sub(r"<script.*?</script>|<style.*?</style>", "", h, flags=re.S)
    text = html.unescape(re.sub(r"<[^>]+>", " ", body)); text = re.sub(r"\s+", " ", text)
    open("pages/" + u.rsplit("/", 1)[1] + ".txt", "w", encoding="utf-8").write(text)
    if d < 2:
        for l in set(re.findall(r'/documentation/metahuman/[a-z0-9-]+', h)):
            if l not in seen: queue.append((l, d + 1))
print(len(seen), "pages")
