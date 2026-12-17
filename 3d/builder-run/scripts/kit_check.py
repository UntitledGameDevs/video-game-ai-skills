"""Has this machine and this run everything the steps name? Run it before the first picture (builder-run, step 1).
A run that finds a missing tool or skill halfway writes a stand-in on the spot; this finds it first.

A skill says which skills it runs on a `calls:` line in the front matter of its SKILL.md (`calls: a, b`). This tool
follows that line, and the called skills' own lines, to the end: the chain. Skills are found beside each other (in
your project's skill folder, or in a run folder's `skill/`), or one section over, as this repo lays them out
(`3d/<skill>` and `roblox/<skill>`).

Usage:
  python kit_check.py --skill <name> [--blender <path>] [--ffmpeg <path>]
      this machine: every skill in <name>'s chain is installed beside this one, the measuring tools' libraries are
      in THIS Python, FFmpeg is found, and Blender (from --blender, the BLENDER environment variable, or PATH)
      starts and says its version
  python kit_check.py --run <run folder> --skill <name> [--partial]
      a builder's run folder (the layout in builder-run's SKILL.md, step 1): what it must hold, the whole chain of
      <name> copied under skill/, nothing it must not hold, and TOOLS.md naming a full path that exists for python,
      blender and ffmpeg. --partial also wants fixed/ (the approved model a partial run builds against)
  python kit_check.py --hash <folder>
      one fingerprint of every file in a folder: note the skill copy's before a run, compare after
Prints one line per item and PASS or FAIL (exit 0 or 1).
The measuring tools run with a Python that has numpy, Pillow and SciPy, never Blender's own Python (it lacks them).
"""
import hashlib
import importlib
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[2]        # the folder that holds the skill folders
LIBS = ('numpy', 'PIL', 'scipy')
RUN_NEEDS = ['BRIEF.md', 'TOOLS.md', 'PROMPT.md', 'concept', 'show']
RUN_NEVER = ('retired', '__pycache__', '.git', '.env', '.ssh', 'auth.json', 'credentials.json', '.credentials.json',
             'hosts.yml', 'id_rsa')
RUN_NEVER_ENDS = ('.token', '.pem', '.key', '.pyc')


def line(ok, text):
    print(('ok      ' if ok else 'MISSING ') + text)
    return ok


def calls_of(skill_md):
    """The skills named on a SKILL.md's `calls:` line (front matter only)."""
    try:
        text = skill_md.read_text(encoding='utf-8')
    except OSError:
        return []
    parts = text.split('---')
    front = parts[1] if text.lstrip().startswith('---') and len(parts) > 2 else ''
    m = re.search(r'^\s*calls:\s*(.+)$', front, re.M)
    return [w.strip() for w in m.group(1).split(',') if w.strip()] if m else []


def find(name, root):
    """A skill's folder: beside the others in root, or in a sibling section folder (the repo's own layout)."""
    if (root / name / 'SKILL.md').exists():
        return root / name
    for section in sorted(d for d in root.parent.iterdir() if d.is_dir() and not d.name.startswith('.')):
        if (section / name / 'SKILL.md').exists():
            return section / name
    return root / name


def chain(name, root):
    """<name> and every skill it calls, and they call, each once. Two skills may name each other: `seen` ends it."""
    seen, todo = [], [name]
    while todo:
        n = todo.pop(0)
        if n in seen:
            continue
        seen.append(n)
        todo += calls_of(find(n, root) / 'SKILL.md')
    return seen


def check_chain(name, root, where):
    ok = True
    for n in chain(name, root):
        ok &= line((find(n, root) / 'SKILL.md').exists(), f'{where}{n}/SKILL.md' + ('' if n == name else ' (called)'))
    return ok


def fingerprint(folder):
    h = hashlib.sha256()
    for f in sorted(p for p in Path(folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc'):
        h.update(f.relative_to(folder).as_posix().encode()); h.update(f.read_bytes())
    return h.hexdigest()[:16]


def check_kit(name, blender=None, ffmpeg=None):
    ok = check_chain(name, SKILLS, '')
    for lib in LIBS:
        try:
            importlib.import_module(lib); line(True, 'import ' + lib)
        except ImportError:
            ok &= line(False, f'import {lib} (in {sys.executable}: install numpy, Pillow and SciPy for this Python)')
    ff = ffmpeg or shutil.which('ffmpeg')
    ok &= line(bool(ff) and Path(ff).exists(), f'ffmpeg {ff or "(not found: --ffmpeg <path> or put it on PATH)"}')
    bl = blender or os.environ.get('BLENDER') or shutil.which('blender')
    if bl and Path(bl).exists():
        try:
            r = subprocess.run([bl, '--version'], capture_output=True, text=True, timeout=120)
            ver = next((x for x in r.stdout.splitlines() if x.startswith('Blender')), '').strip()
        except (OSError, subprocess.TimeoutExpired):
            ver = ''
        ok &= line(bool(ver), f'blender {bl} ({ver or "did not start"})')
        m = re.match(r'Blender (\d+)', ver)
        if m and int(m.group(1)) < 5:
            print(f'warn    {ver}: the skills were run on Blender 5; older versions may differ')
    else:
        ok &= line(False, 'blender (not found: --blender <path>, the BLENDER variable, or PATH)')
    print('PASS' if ok else 'FAIL')
    return ok


def check_run(run, name, partial=False):
    ok = True
    for n in RUN_NEEDS + (['fixed'] if partial else []):
        ok &= line((run / n).exists(), n)
    ok &= check_chain(name, run / 'skill', 'skill/')
    bad = [p for p in run.rglob('*') if p.name in RUN_NEVER or p.name.startswith('.env') or p.name.endswith(RUN_NEVER_ENDS)]
    for p in bad:
        print('MUST GO ' + p.relative_to(run).as_posix() + ' (the builder reads every file in its folder)')
    ok &= not bad
    tools = (run / 'TOOLS.md').read_text(encoding='utf-8') if (run / 'TOOLS.md').exists() else ''
    paths = re.findall(r'`([^`\s]*[\\/][^`]+)`', tools)
    for word in ('python', 'blender', 'ffmpeg'):
        hit = [p for p in paths if word in Path(p).name.lower()]
        ok &= line(bool(hit) and all(Path(p).exists() for p in hit), f'TOOLS.md gives a full path that exists for {word}')
    if re.search(r'\bcodex\b', tools, re.I):
        ok = False; print('MUST GO codex in TOOLS.md (the builder never starts another builder)')
    print('PASS' if ok else 'FAIL')
    return ok


def arg(a, flag):
    return a[a.index(flag) + 1] if flag in a and a.index(flag) + 1 < len(a) else None


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help'):
        print(__doc__); sys.exit(2)
    if a[0] == '--hash' and len(a) == 2:
        print(fingerprint(Path(a[1]).resolve())); sys.exit(0)
    name = arg(a, '--skill')
    if not name:
        print(__doc__); sys.exit(2)
    if '--run' in a:
        sys.exit(0 if check_run(Path(arg(a, '--run')).resolve(), name, '--partial' in a) else 1)
    sys.exit(0 if check_kit(name, arg(a, '--blender'), arg(a, '--ffmpeg')) else 1)
