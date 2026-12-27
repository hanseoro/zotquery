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
    """Describe a whole tree, keeping "and", "or" and "not" correct."""
    node = unwrap(node)
    if not node:
        return "none"
    if "prereqType" in node:
        return describe_leaf(node)

    if len(node) != 1 or next(iter(node)) not in ("AND", "OR", "NOT"):
        raise ValueError(f"Unknown prerequisite group: {list(node)}")
    op, children = next(iter(node.items()))

    if op == "NOT":
        target = unwrap(children[0] if len(children) == 1 else {"OR": children})
        text = describe_tree(target)
        return f"not {text}" if "prereqType" in target else f"not ({text})"

    other_op = "OR" if op == "AND" else "AND"
    parts = []
    for child in children:
        child = unwrap(child)
        text = describe_tree(child)
        if other_op in child:
            text = f"({text})"
        parts.append(text)
    return f" {op.lower()} ".join(parts) or "none"


def unwrap(node: dict) -> dict:
    """Strip AND/OR groups that hold a single child. Never strip NOT."""
    while len(node) == 1:
        op, children = next(iter(node.items()))
        if op not in ("AND", "OR") or len(children) != 1:
            break
        node = children[0]
    return node
