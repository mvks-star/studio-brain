---
type: code
tags: [code, py]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/claude-setup/tools/gemini_critic.py"
lines: 87
---
> Код из `rstudio-skills/claude-setup/tools/gemini_critic.py` (2026-12-06, 62ff3a5, 87 строк). Карточка: [[claude-setup]] · Репозиторий: [[rstudio-skills]]

```python
"""Gemini render critic (copied from video-skills, branch ccr-db1559b0-uq9a9a). python3 claude-setup/tools/gemini_critic.py --kind ui|character --ref REF.png --render R1.png [R2.png ...] [--focus "face, hair"] [--code src.js] [--effort high] [--out notes.md]
The key is injected by the environment's network proxy (never stored here). Free-tier chain: Gemini 4 Hydrogen and the Flash models (20/day each), then Flash-Lite (500/day), then Gemma 4."""
import argparse, base64, json, sys, time, urllib.request, urllib.error

URL = 'https://generativelanguage.googleapis.com/v1beta/openai/chat/completions'
CHAIN = ['gemini-4-hydrogen', 'gemini-3.8-flash', 'gemini-3.6-flash', 'gemini-3-flash-preview', 'gemini-2.5-flash',
         'gemini-3.5-flash-lite', 'gemini-3.1-flash-lite', 'gemma-4-31b-it']
PROMPT = """You are a strict 3D character art critic. Image 1 is the REFERENCE; the others are RENDERS of a procedural model trying to match it.
List concrete differences, most important first, as short bullets: proportions (head size, eye spacing, jaw shape, shoulders, waist, legs), silhouette, hair shape and volume, clothing shape and folds, shading and colour, clipping or artefacts.
For each bullet name the body part, what is wrong, and the direction of the fix (e.g. "eyes: 15% too far apart, move inward"). Skip praise. Max 12 bullets.{focus}"""

PROMPTS = {
    "character": PROMPT,
    "ui": """You are a strict game UI art director. Image 1 is the REFERENCE screen; the others are RESULT screenshots that must match it 1:1.
List concrete differences, most important first, as short bullets: layout and proportions (header height, paddings, element sizes as % of the window), colours and gradients (give hex where you can), borders and strokes (thickness in px, inner/outer, colour), text (font look, size, outline colour and thickness, shadow offset), icons, corners, textures. Name the element, what is wrong and the direction of the fix. Skip praise. Max 12 bullets. Then a score 1-10.{focus}""",
}

CODE_PROMPT = """
After the bullets, add a section "## Code edits": up to 6 edits to the source below that would fix the top issues, each as
OLD: <exact single line or fragment copied from the source>
NEW: <replacement>
WHY: <one line>
Prefer changing numbers/parameters over rewrites. Keep every edit syntactically valid.

SOURCE:
"""


def img(path):
    mime = 'image/png' if path.lower().endswith('.png') else 'image/jpeg'
    return {'type': 'image_url', 'image_url': {'url': f'data:{mime};base64,' + base64.b64encode(open(path, 'rb').read()).decode()}}


def ask(model, content, effort):
    msg = {'model': model, 'messages': [{'role': 'user', 'content': content}]}
    if effort and model.startswith('gemini'):
        msg['reasoning_effort'] = effort
    body = json.dumps(msg).encode()
    req = urllib.request.Request(URL, body, {'Content-Type': 'application/json', 'Authorization': 'Bearer proxy-injected'})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.load(r)['choices'][0]['message']['content']


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--ref', required=True)
    a.add_argument('--render', nargs='+', required=True)
    a.add_argument('--focus', default='')
    a.add_argument('--out')
    a.add_argument('--code', help='source file; Gemini answers with concrete edits to it')
    a.add_argument('--context', help='text file describing the build environment, sent before the images')
    a.add_argument('--model', help='use only this model (retried on 502/503/504/429)')
    a.add_argument('--kind', default='character', choices=['character', 'ui'], help='prompt preset: 3D character or game UI')
    a.add_argument('--effort', default='high', choices=['none', 'low', 'medium', 'high'])
    args = a.parse_args()
    content = [{'type': 'text', 'text': PROMPTS[args.kind].format(focus=f'\nFocus on: {args.focus}.' if args.focus else '')}, img(args.ref)] + [img(p) for p in args.render]
    if args.context:
        content.insert(1, {'type': 'text', 'text': open(args.context).read()})
    if args.code:
        content.append({'type': 'text', 'text': CODE_PROMPT + open(args.code).read()})
    for attempt in range(3):
        for model in ([args.model] * 6 if args.model else [CHAIN[0]] * 3 + CHAIN[1:]):
            try:
                text = ask(model, content, None if args.effort == 'none' else args.effort)
                out = f'<!-- {model} -->\n{text}\n'
                if args.out:
                    open(args.out, 'w').write(out)
                print(out)
                return
            except (TimeoutError, urllib.error.URLError) as e:
                if isinstance(e, urllib.error.HTTPError):
                    print(f'warn: {model} HTTP {e.code}', file=sys.stderr)
                    if (model == CHAIN[0] or args.model) and e.code in (429, 502, 503, 504):
                        time.sleep(20)
                    if e.code not in (400, 404, 429, 500, 502, 503, 504):
                        raise
                else:
                    print(f'warn: {model} {e}', file=sys.stderr)
                continue
        print('warn: all models busy, waiting 60 s', file=sys.stderr)
        time.sleep(60)
    sys.exit('gemini_critic: quota exhausted')


if __name__ == '__main__':
    main()
```
