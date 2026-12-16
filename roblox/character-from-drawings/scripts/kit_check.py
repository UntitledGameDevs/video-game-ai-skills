"""Has this machine and this run everything the steps name? Run it before the first picture (character-from-drawings,
step 1). An earlier run found missing tools and a Python without Pillow and SciPy only when it reached those steps,
and wrote stand-ins mid-run; this finds it first.

Usage:
  python kit_check.py [--blender <path>] [--ffmpeg <path>]
      the skill folder's own files, the measuring tools' libraries in THIS Python, FFmpeg, and Blender (from
      --blender, the BLENDER environment variable, or PATH), which must start and say its version
  python kit_check.py --run <run folder>
      a builder's run folder (the layout in SKILL.md, "Starting the builder"): what it must hold, nothing it must not
      hold, and TOOLS.md naming a full path that exists for python, blender and ffmpeg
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

SKILL = Path(__file__).resolve().parent.parent
FILES = ['SKILL.md', 'README.md', 'references/standard-rigs.json', 'references/body-styles.md',
         'references/roblox-style.md', 'references/details.md', 'references/clay-muscles.md',
         'references/concept-match.md', 'references/picture-dissection.md'] + [
    f'scripts/{n}.py' for n in ('kit_check', 'sheet_cameras', 'sheet_agreement', 'sheet_join', 'concept_match',
                                'contact_edges', 'body_style', 'rig_points', 'outline_match', 'place_check',
                                'form_match', 'clay_muscles', 'clay_compare', 'hair_check', 'hair_masks', 'turn_film')]
LIBS = ('numpy', 'PIL', 'scipy')
RUN_NEEDS = ['BRIEF.md', 'TOOLS.md', 'PROMPT.md', 'concept', 'show', 'skill/SKILL.md', 'skill/scripts/sheet_agreement.py',
             'skill/references/standard-rigs.json']
RUN_NEVER = ('retired', '__pycache__', '.git', '.env', '.ssh', 'auth.json', 'credentials.json', '.credentials.json',
             'hosts.yml', 'id_rsa')
RUN_NEVER_ENDS = ('.token', '.pem', '.key', '.pyc')


def line(ok, text):
    print(('ok      ' if ok else 'MISSING ') + text)
    return ok


def fingerprint(folder):
    h = hashlib.sha256()
    for f in sorted(p for p in Path(folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc'):
        h.update(f.relative_to(folder).as_posix().encode()); h.update(f.read_bytes())
    return h.hexdigest()[:16]


def check_kit(blender=None, ffmpeg=None):
    ok = True
    for f in FILES:
        ok &= line((SKILL / f).exists(), f)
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
        good = bool(ver)
        ok &= line(good, f'blender {bl} ({ver or "did not start"})')
        m = re.match(r'Blender (\d+)', ver)
        if m and int(m.group(1)) < 5:
            print(f'warn    {ver}: the skill was run on Blender 5; older versions may differ')
    else:
        ok &= line(False, 'blender (not found: --blender <path>, the BLENDER variable, or PATH)')
    print('PASS' if ok else 'FAIL')
    return ok


def check_run(run):
    ok = True
    for n in RUN_NEEDS:
        ok &= line((run / n).exists(), n)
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


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] in (['-h'], ['--help']):
        print(__doc__); sys.exit(2)
    if a[:1] == ['--hash']:
        print(fingerprint(Path(a[1]).resolve())); sys.exit(0)
    if a[:1] == ['--run']:
        sys.exit(0 if check_run(Path(a[1]).resolve()) else 1)
    bl = a[a.index('--blender') + 1] if '--blender' in a else None
    ff = a[a.index('--ffmpeg') + 1] if '--ffmpeg' in a else None
    sys.exit(0 if check_kit(bl, ff) else 1)
