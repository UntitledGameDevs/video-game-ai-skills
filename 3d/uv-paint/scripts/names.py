"""Names that mean something to more than one paint tool: one author for the list.

Plain Python with no Blender. The review ground (the floor a review camera stands on) is never painted and never exported.
"""

# Review-only objects every paint tool skips.
REVIEW_PREFIXES = ('ReviewGround', 'Ground', 'Lawn')


def is_review_ground(name):
    """The review ground only: the exact name, or the name plus a number or a suffix after '.' or '_' (Ground, Ground.001,
    Lawn_2). A plain prefix test would also drop every 'Groundcover' plant."""
    return any(name == p or (name.startswith(p) and name[len(p)] in '._0123456789') for p in REVIEW_PREFIXES)
