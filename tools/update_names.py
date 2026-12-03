# RiichiLab の対局一覧から bot 名を集め、names/YYYY-MM-DD.json に保存する
import json, os, time, urllib.request
API = 'https://api.riichi.dev/api/v1/games?limit=100&offset=%d'
MAX = int(os.environ.get('MAX_OFFSET') or '3000')
D = 'names'
os.makedirs(D, exist_ok=True)
cache, dirty = {}, set()

def load(day):
    if day not in cache:
        p = f'{D}/{day}.json'
        cache[day] = json.load(open(p)) if os.path.exists(p) else {}
    return cache[day]

off, stale = 0, 0
while off <= MAX:
    req = urllib.request.Request(API % off, headers={'User-Agent': 'riichilab-tenhou-names'})
    data = None
    for _ in range(3):
        try:
            data = json.load(urllib.request.urlopen(req, timeout=30))['data']
            break
        except Exception as e:
            print('retry', off, e)
            time.sleep(5)
    if not data:
        break
    new = 0
    for g in data:
        day = g['played_at'][:10]
        m = load(day)
        if g['id'] in m:
            continue
        m[g['id']] = '|'.join(p['bot_name'] for p in sorted(g['players'], key=lambda p: p['seat']))
        dirty.add(day)
        new += 1
    stale = stale + 1 if new == 0 else 0
    if stale >= 3:
        break
    off += 100
    time.sleep(0.5)

for day in dirty:
    with open(f'{D}/{day}.json', 'w') as f:
        json.dump(dict(sorted(cache[day].items())), f, ensure_ascii=False, separators=(',', ':'))
print('updated', sorted(dirty), 'last offset', off)
