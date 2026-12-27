"""Turn the API's nested prerequisite trees into readable text."""


def describe_leaf(leaf: dict) -> str:
    """Describe one requirement: a course, an exam or a standing."""
    kind = leaf["prereqType"]
    if kind == "course":
        text = leaf["courseId"]
    elif kind == "exam":
        text = leaf["examName"]
    elif kind == "standing":
        text = leaf["standing"]["value"]
    else:
        raise ValueError(f"Unknown prerequisite type: {kind}")

    if leaf.get("minGrade"):
        text += f" (min {leaf['minGrade']})"
    if leaf.get("coreq"):
        text += " (can be taken at the same time)"
    return text


def describe_tree(node: dict) -> str:
    """Describe a whole tree, keeping "and" and "or" correct."""
    if not node:
        return "none"
    if "prereqType" in node:
        return describe_leaf(node)

    if len(node) != 1 or next(iter(node)) not in ("AND", "OR"):
        raise ValueError(f"Unknown prerequisite group: {list(node)}")
    op, children = next(iter(node.items()))

    if len(children) == 1:
        return describe_tree(children[0])

    parts = []
    for child in children:
        text = describe_tree(child)
        while "prereqType" not in child and len(next(iter(child.values()))) == 1:
            child = next(iter(child.values()))[0]
        if "prereqType" not in child and op not in child:
            text = f"({text})"
        parts.append(text)
    return f" {op.lower()} ".join(parts) or "none"
