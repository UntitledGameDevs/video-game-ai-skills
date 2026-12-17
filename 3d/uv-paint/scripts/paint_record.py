"""What was asked, what was sent, what came back: the paint record of one asset.

Three things are easy to lose: the owner's two answers about the look, exactly what each picture call was given, and the first
result once a retry has replaced it. Like a darkroom log: the negative is filed before anyone retouches the print.

    python paint_record.py brief <record.json> --surface base|full --edges match|worn|none [--said "<the owner's words>"]
                                 [--by owner|delegated]
    python paint_record.py add <record.json> --sheet <name> --model <picture model> --prompt <prompt.txt>
                               --image <first.png> [--image <second.png> ...] --result <what came back.png>
                               [--focused | --why "<the reason for a full repaint>"] [--shipped WxH] [--note "<...>"]
    python paint_record.py show <record.json>

brief: the two questions, asked BEFORE any picture call and carried through every revision.
  --surface base  the painted base colour only          | full   bumps and finish too (height, normal, roughness, metal)
  --edges   match the edge wear seen in the reference   | worn   heavier, uneven worn brushing   | none   no painted edge accents
  --by delegated when the owner left the choice to the builder (say which was chosen, and from what in the reference).
  A later `brief` that changes an answer is kept beside the old one, never over it.
add: one picture call. The pictures are listed in the order they were sent. The result is copied, untouched, to
  passes/<sheet>-pass<N>.png beside the record and never overwritten: the first pass of every sheet stays as it came back.
  A second call on a sheet is a FOCUSED edit of the miss (--focused, with the first pass kept), or a full repaint with its
  reason (--why): the rule is to fix only the miss. The painted size is written apart from the shipped size (--shipped).
It refuses (last line `paint_record: FAIL (<reason>)`, exit 1): a call before the brief; a result or picture that is not there;
a second full pass with no reason; a focused edit of a sheet with no first pass. Standard library and Pillow.
"""
import datetime
import hashlib
import json
import os
import shutil
import sys

SURFACE, EDGES = ('base', 'full'), ('match', 'worn', 'none')


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def size_of(path):
    try:
        from PIL import Image
        with Image.open(path) as im:
            return list(im.size)
    except Exception:
        return None


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def stop(why):
    print('paint_record: FAIL (%s)' % why)
    sys.exit(1)


def opts(a, single, multi=(), flags=()):
    out, i = {m: [] for m in multi}, 0
    while i < len(a):
        if a[i] in flags:
            out[a[i]] = True
            i += 1
        elif a[i] in single or a[i] in multi:
            if i + 1 >= len(a):
                stop('%s needs a value' % a[i])
            if a[i] in multi:
                out[a[i]].append(a[i + 1])
            else:
                out[a[i]] = a[i + 1]
            i += 2
        else:
            stop('unknown option %s' % a[i])
    return out


def load(path):
    return json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {'brief': None, 'brief_history': [], 'calls': []}


def save(path, rec):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    json.dump(rec, open(path, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)


def cmd_brief(path, a):
    o = opts(a, ('--surface', '--edges', '--said', '--by'))
    if o.get('--surface') not in SURFACE or o.get('--edges') not in EDGES:
        stop('the two answers are --surface %s and --edges %s' % ('|'.join(SURFACE), '|'.join(EDGES)))
    rec = load(path)
    new = {'surface': o['--surface'], 'edges': o['--edges'], 'said': o.get('--said', ''), 'by': o.get('--by', 'owner'), 'time': now()}
    old = rec.get('brief')
    changed = bool(old) and (old['surface'], old['edges']) != (new['surface'], new['edges'])
    if changed:
        rec['brief_history'].append(old)
    rec['brief'] = new
    save(path, rec)
    print('paint_record: PASS (surface %s, edges %s, by %s%s)' % (new['surface'], new['edges'], new['by'],
          '; the earlier answer is kept in brief_history' if changed else ''))


def cmd_add(path, a):
    o = opts(a, ('--sheet', '--model', '--prompt', '--result', '--why', '--shipped', '--note'), multi=('--image',), flags=('--focused',))
    rec = load(path)
    if not rec.get('brief'):
        stop('no brief yet: ask the two questions first (surface, edges), then `paint_record.py brief`')
    for need in ('--sheet', '--model', '--prompt', '--result'):
        if not o.get(need):
            stop('%s is needed' % need)
    if not o['--image']:
        stop('at least one --image: the pictures in the order they were sent')
    for p in o['--image'] + [o['--prompt'], o['--result']]:
        if not os.path.isfile(p):
            stop('not there: %s' % p)
    before = [c for c in rec['calls'] if c['sheet'] == o['--sheet']]
    if o.get('--focused') and not before:
        stop('a focused edit of %s needs its first pass on record' % o['--sheet'])
    if before and not o.get('--focused') and not o.get('--why'):
        stop('%s already has a pass: fix only the miss (--focused), or give the reason for a full repaint (--why)' % o['--sheet'])
    n = len(before) + 1
    keep_dir = os.path.join(os.path.dirname(os.path.abspath(path)), 'passes')
    os.makedirs(keep_dir, exist_ok=True)
    kept = os.path.join(keep_dir, '%s-pass%d%s' % (o['--sheet'], n, os.path.splitext(o['--result'])[1] or '.png'))
    if os.path.exists(kept):
        stop('%s is already kept: a kept pass is never written over' % os.path.basename(kept))
    shutil.copyfile(o['--result'], kept)
    if sha(kept) != sha(o['--result']):
        stop('the kept copy differs from the result')
    call = {'sheet': o['--sheet'], 'pass': n, 'kind': 'first' if n == 1 else ('focused' if o.get('--focused') else 'repaint'),
            'why': o.get('--why', ''), 'time': now(), 'model': o['--model'],
            'images': [{'order': k + 1, 'file': p, 'sha256': sha(p), 'size': size_of(p)} for k, p in enumerate(o['--image'])],
            'prompt': {'file': o['--prompt'], 'sha256': sha(o['--prompt']), 'text': open(o['--prompt'], encoding='utf-8').read()},
            'result': {'kept': os.path.relpath(kept, os.path.dirname(os.path.abspath(path))).replace(os.sep, '/'),
                       'sha256': sha(kept), 'painted_size': size_of(kept)},
            'shipped_size': [int(v) for v in o['--shipped'].lower().split('x')] if o.get('--shipped') else None,
            'brief': {'surface': rec['brief']['surface'], 'edges': rec['brief']['edges']}, 'note': o.get('--note', '')}
    rec['calls'].append(call)
    save(path, rec)
    ps = call['result']['painted_size']
    print('paint_record: PASS (%s pass %d, %s, %d picture(s) sent, painted %s, kept untouched as %s)' % (
        call['sheet'], n, call['kind'], len(call['images']), '%dx%d' % tuple(ps) if ps else 'size not read', call['result']['kept']))


def cmd_show(path):
    if not os.path.exists(path):
        stop('no record at %s' % path)
    rec = load(path)
    b = rec.get('brief')
    print('brief: %s' % ('NOT ASKED' if not b else 'surface %s, edges %s (by %s, %s)%s' % (
        b['surface'], b['edges'], b['by'], b['time'], '; said: ' + b['said'] if b['said'] else '')))
    for c in rec['calls']:
        ps = c['result']['painted_size']
        print('%s pass %d (%s) %s  model %s  sent: %s  painted %s%s  kept %s' % (
            c['sheet'], c['pass'], c['kind'], c['time'], c['model'], ', '.join(os.path.basename(i['file']) for i in c['images']),
            '%dx%d' % tuple(ps) if ps else '?', ', shipped %dx%d' % tuple(c['shipped_size']) if c['shipped_size'] else '',
            c['result']['kept']))
    print('paint_record: PASS (%d call(s) on %d sheet(s))' % (len(rec['calls']), len({c['sheet'] for c in rec['calls']})))


def main(a):
    if len(a) < 2 or a[0] not in ('brief', 'add', 'show'):
        print(__doc__)
        sys.exit(2)
    if a[0] == 'brief':
        cmd_brief(a[1], a[2:])
    elif a[0] == 'add':
        cmd_add(a[1], a[2:])
    else:
        cmd_show(a[1])


if __name__ == '__main__':
    main(sys.argv[1:])
