"""Built-in courses. Order here = order of crafts on the Academy page."""
from . import baking, beads, calligraphy, chocoberry, gypsum, knitting, mentors, resin, salon, sewing, smm, stylist

ALL_COURSES = [mentors, sewing, beads, baking, smm, chocoberry, resin, gypsum, calligraphy, knitting, salon, stylist]

# The platform owner reviewed the built-in courses and approved all of them on this date.
# Built-in lessons are therefore seeded as "approved". The weekly `flask check-videos` still
# moves any lesson whose video disappears back to "unchecked".
OWNER_APPROVED_ON = "2026-11-26"
OWNER_APPROVAL_NOTE = f"Platforma egasi tomonidan tasdiqlangan ({OWNER_APPROVED_ON})."
