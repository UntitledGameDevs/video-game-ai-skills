"""One reader of a texture key, so no paint tool carries a project's default.

A texture key is your project's own file (never kept in this folder): a paint-by-number legend. Each slot (a material) has a
flat KEY colour for the template, the words that tell the painter what it is, and one or more colour columns to paint it in:

    {"style": "<how this project's textures look, in a sentence or two>",        (optional)
     "column": "<the colour column to use when none is asked for>",              (optional)
     "slots": {"plank": {"key": "#F58231", "paint": "sawn wooden planks", "meadow": "#CD6927", "snow": "#B9A28A",
                         "rough": 0.78, "metal": 0}, ...}}

The colour column and the style words come from the key itself. Standard library only: Blender's Python imports it too.
"""
import json
import re

NOT_A_COLUMN = ('key', 'paint', 'skip_check', 'rough', 'metal')
HEX = re.compile(r'#[0-9A-Fa-f]{6}$')
STYLE = 'in the painted style of the attached concept'


def load(path):
    """-> (slots, the whole document)."""
    doc = json.load(open(path, encoding='utf-8'))
    if 'slots' not in doc:
        raise ValueError('%s has no "slots": is it a texture key?' % path)
    return doc['slots'], doc


def column(doc, asked=None):
    """The colour column to paint from: the one asked for, else the key's own "column", else the first colour column of the first
    slot (so a key with one column needs no option at all)."""
    if asked:
        return asked
    if doc.get('column'):
        return doc['column']
    for entry in doc.get('slots', {}).values():
        for name, value in entry.items():
            if name not in NOT_A_COLUMN and isinstance(value, str) and HEX.match(value):
                return name
    return None


def colour(entry, col, base=None):
    """A slot's colour in column `col`; a slot with no such column falls back to the key's base column, then to its first colour."""
    for name in (col, base):
        if name and isinstance(entry.get(name), str) and HEX.match(entry[name]):
            return entry[name]
    for name, value in entry.items():
        if name not in NOT_A_COLUMN and isinstance(value, str) and HEX.match(value):
            return value
    raise ValueError('a slot has no #RRGGBB colour to paint in (its entries: %s)' % ', '.join(entry))


def style(doc):
    return doc.get('style') or STYLE


def rough(entry, fallback):
    return float(entry['rough']) if isinstance(entry.get('rough'), (int, float)) else fallback


def metal(entry, fallback=0.0):
    return float(entry['metal']) if isinstance(entry.get('metal'), (int, float)) else fallback
