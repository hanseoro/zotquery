"""Q10: What is the full chain of courses needed before MATH 140C?"""

import time

from zotquery.anteater import fetch_course
from zotquery.prerequisites import prerequisite_chain


def fetch_slowly(name: str) -> dict:
    time.sleep(0.5)  # avoid sending requests in a burst
    return fetch_course(name)


chain = prerequisite_chain("MATH 140C", fetch_slowly)
print(f"{len(chain)} courses in the chain, including MATH 140C")
for name, needs in chain.items():
    print(f"{name}: {needs}")
