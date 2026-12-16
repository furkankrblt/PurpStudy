import json

from purpstudy.paths import I18N_DIR

_strings: dict = {}


def load(locale: str = "tr") -> None:
    global _strings
    with open(I18N_DIR / f"{locale}.json", encoding="utf-8") as handle:
        _strings = json.load(handle)


def tr(key: str, **kwargs):
    node = _strings
    for part in key.split("."):
        if not isinstance(node, dict) or part not in node:
            return key
        node = node[part]
    if isinstance(node, str) and kwargs:
        return node.format(**kwargs)
    return node
