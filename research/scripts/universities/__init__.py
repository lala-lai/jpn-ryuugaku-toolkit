# -*- coding: utf-8 -*-
"""University registry.

Drop a new ``<key>.py`` in this directory exposing a module-level
``UNIVERSITY`` dict (copy ``_template.py``) and it is picked up automatically —
no registration step.
"""

import importlib
import os

_REQUIRED_TOP = ("key", "name_zh", "nondegree", "candidates")
_REQUIRED_ND = ("status_name", "verdict", "path_coef", "coef_reason", "fields")
_REQUIRED_CAND = ("name", "dept", "email", "mail_conf", "s1", "s2", "s3", "s4", "s5",
                  "conf", "risk", "action", "evid", "url")


def _validate(uni, origin):
    for k in _REQUIRED_TOP:
        if k not in uni:
            raise ValueError(f"{origin}: UNIVERSITY is missing required key {k!r}")
    for k in _REQUIRED_ND:
        if k not in uni["nondegree"]:
            raise ValueError(f"{origin}: nondegree is missing required key {k!r}")
    for i, c in enumerate(uni["candidates"]):
        for k in _REQUIRED_CAND:
            if k not in c:
                raise ValueError(f"{origin}: candidate #{i} ({c.get('name')}) is missing {k!r}")
        for k in ("s1", "s2", "s3", "s4", "s5"):
            if not (0 <= c[k] <= 5):
                raise ValueError(f"{origin}: candidate {c['name']} has {k}={c[k]}, must be 0-5")
    return uni


def load_all():
    out = {}
    here = os.path.dirname(os.path.abspath(__file__))
    from directions import DIRECTIONS
    from lab_size import LAB_SIZE
    for fn in sorted(os.listdir(here)):
        if not fn.endswith(".py") or fn.startswith("_"):
            continue
        mod = importlib.import_module(f"universities.{fn[:-3]}")
        uni = getattr(mod, "UNIVERSITY", None)
        if uni:
            uni = _attach_overlay(uni, DIRECTIONS, "direction", "研究方向", fn)
            uni = _attach_overlay(uni, LAB_SIZE, "lab_size", "组规模・成员构成", fn)
            out[uni["key"]] = _validate(uni, fn)
    return out


def _attach_overlay(uni, table, field, label, origin):
    """Fill one descriptive field per candidate, preferring an inline value.

    Prefer an inline ``field="..."`` on the candidate dict (what a new university
    should do); fall back to the overlay map. Raise rather than silently emitting
    an empty column, so the overlay cannot drift out of sync.
    """
    for c in uni["candidates"]:
        if c.get(field):
            continue
        try:
            c[field] = table[(uni["key"], c["name"])]
        except KeyError:
            raise ValueError(
                f"{origin}: {uni['key']}/{c['name']} has no {label}. "
                f'Add {field}="..." to the candidate dict, or an entry to '
                f"{'directions' if field == 'direction' else 'lab_size'}.py"
            ) from None
    return uni


def load(key):
    all_unis = load_all()
    if key not in all_unis:
        raise KeyError(f"unknown university {key!r}; available: {sorted(all_unis)}")
    return all_unis[key]
