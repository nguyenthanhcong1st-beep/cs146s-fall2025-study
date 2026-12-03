import re

LIST_MARKER = re.compile(r"^(?:[-+*]|\d+[.)])\s+")
CHECKBOX = re.compile(r"^\[([ xX])\](?:\s+(.*))?$")
ACTION_PREFIX = re.compile(r"^(?:todo|action):\s*\S", re.IGNORECASE)
FENCE = re.compile(r"^(`{3,}|~{3,})(.*)$")


def extract_action_items(text: str) -> list[str]:
    items: dict[str, str] = {}
    fence = ""
    for raw_line in text.splitlines():
        line = raw_line.strip()
        marker = FENCE.fullmatch(line)
        if fence:
            if marker:
                ticks, trailing_text = marker.groups()
                if ticks[0] == fence[0] and len(ticks) >= len(fence) and not trailing_text.strip():
                    fence = ""
            continue
        if marker:
            ticks, info = marker.groups()
            # CommonMark permits backticks in tilde fence info strings only.
            if ticks[0] == "~" or "`" not in info:
                fence = ticks
                continue

        line = LIST_MARKER.sub("", line, count=1)
        checkbox = CHECKBOX.fullmatch(line)
        if checkbox:
            item = checkbox[2]
            if checkbox[1] != " " or not item:
                continue
        elif ACTION_PREFIX.match(line) or (line.endswith("!") and line.rstrip("!").strip()):
            item = line
        else:
            continue

        key = " ".join(item.casefold().split())
        items.setdefault(key, item)

    return list(items.values())
