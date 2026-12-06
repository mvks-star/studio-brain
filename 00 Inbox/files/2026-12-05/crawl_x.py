"""Recursive crawl of X posts/articles through api.fxtwitter.com: post text, X articles (full text), quotes, embedded posts,
the author's own replies (self-thread) and every URL. Writes crawl/<id>.md and crawl/INDEX.md.
python3 crawl_x.py <id> [<id> ...] --depth 3"""
import json, os, re, sys, time, urllib.request

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'crawl')
os.makedirs(OUT, exist_ok=True)
API = 'https://api.fxtwitter.com'


def get(url):
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'research-crawler'}), timeout=30) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            err = e; time.sleep(2)
    print('FAIL', url, err); return None


def article_md(a, embeds):
    c = a['content']; ents = c.get('entityMap', {})
    if isinstance(ents, list): ents = {str(e.get('key', i)): e.get('value', e) for i, e in enumerate(ents)}
    out = [f"### ARTICLE: {a['title']}", f"(article id {a['id']}, {a.get('created_at')})", '']
    for b in c['blocks']:
        t, ty = b['text'], b['type']
        if ty == 'atomic':
            for er in b['entityRanges']:
                e = ents.get(str(er['key']), {}); d = e.get('data', {})
                if e.get('type') == 'MARKDOWN': out.append(d.get('markdown', ''))
                elif e.get('type') == 'TWEET': out.append(f"[embedded post {d['tweetId']}]"); embeds.add(d['tweetId'])
                elif e.get('type') == 'DIVIDER': out.append('---')
                elif e.get('type') == 'LINK': out.append(f"[link {d.get('url')}]")
                else: out.append(f"[{e.get('type', 'media')}]")
            continue
        # inline links inside text blocks
        for er in b.get('entityRanges', []):
            e = ents.get(str(er['key']), {})
            if e.get('type') == 'LINK': t += f"  <{e.get('data', {}).get('url')}>"
        pre = {'header-one': '## ', 'header-two': '### ', 'unordered-list-item': '- ', 'ordered-list-item': '1. ', 'blockquote': '> '}.get(ty, '')
        out.append(pre + t)
    return '\n\n'.join(out)


def crawl(ids, depth):
    seen, queue, index = set(), [(i, 0, 'seed') for i in ids], []
    while queue:
        tid, d, via = queue.pop(0)
        if tid in seen or d > depth: continue
        seen.add(tid)
        j = get(f'{API}/2/conversation/{tid}')
        st = (j or {}).get('status')
        if not st:
            j2 = get(f'{API}/i/status/{tid}'); st = (j2 or {}).get('tweet')
        if not st: continue
        au = st['author']['screen_name']; nxt = set()
        md = [f"# @{au} — {st.get('created_at')}", f"https://x.com/{au}/status/{tid}  (via {via}, depth {d})",
              f"likes {st.get('likes')} · bookmarks {st.get('bookmarks')} · views {st.get('views')}", '', st.get('text', '')]
        urls = set(re.findall(r'https?://[^\s)\]]+', st.get('text', '')))
        for f in (st.get('raw_text') or {}).get('facets', []):
            if f.get('replacement'): urls.add(f['replacement'])
        if st.get('article'): md += ['', article_md(st['article'], nxt)]
        q = st.get('quote')
        if q:
            md += ['', f"QUOTES: {q.get('url')}"]; nxt.add(q['id'])
        if st.get('media'):
            for m in st['media'].get('all', []): md.append(f"[media {m.get('type')}: {m.get('url')}]")
        # the author's own replies = self-thread / "details below"
        for r in [r for r in ((j or {}).get('thread') or [])[1:] + ((j or {}).get('replies') or []) if isinstance(r, dict) and (r.get('author') or {}).get('screen_name') == au]:
            md += ['', f"--- reply by @{r['author']['screen_name']} ({r['id']}):", r.get('text', '')]
            for f in (r.get('raw_text') or {}).get('facets', []):
                if f.get('replacement'): urls.add(f['replacement'])
            urls |= set(re.findall(r'https?://[^\s)\]]+', r.get('text', '')))
            if r.get('article'): md += ['', article_md(r['article'], nxt)]
            if r.get('quote'): nxt.add(r['quote']['id'])
        for u in urls:
            m = re.search(r'(?:x|twitter)\.com/(?:\w+|i)/status/(\d+)', u)
            if m: nxt.add(m.group(1))
            m = re.search(r'x\.com/i/article/(\d+)', u)
        md += ['', 'URLS:'] + sorted(urls)
        open(os.path.join(OUT, f'{tid}.md'), 'w').write('\n'.join(md))
        index.append(f"- d{d} @{au} {tid} {'[ARTICLE] ' + st['article']['title'] if st.get('article') else ''} — {st.get('text', '')[:90].replace(chr(10), ' ')}")
        for n in nxt: queue.append((n, d + 1, tid))
        time.sleep(0.4)
    open(os.path.join(OUT, 'INDEX.md'), 'w').write('\n'.join(index))
    print('\n'.join(index))


if __name__ == '__main__':
    a = sys.argv[1:]; depth = 3
    if '--depth' in a: depth = int(a[a.index('--depth') + 1]); a = a[:a.index('--depth')]
    crawl(a, depth)
