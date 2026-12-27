"""Q9: What do I need to take before EECS 31? (MATH 140A shows and/or together.)"""

from zotquery.anteater import fetch_course
from zotquery.prerequisites import describe_tree

for name in ("EECS 31", "MATH 140A", "MATH 2D"):
    course = fetch_course(name)
    print(f"{name}: {describe_tree(course['prerequisiteTree'])}")
