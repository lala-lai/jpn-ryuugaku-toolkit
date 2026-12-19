# -*- coding: utf-8 -*-
"""Per-candidate research-direction summaries (optional overlay table).

New universities should put ``direction="..."`` **inline** in the candidate dict
(see ``universities/_template.py``). This overlay exists only for splitting a
large existing dataset out of the university file. It is validated: a candidate
with neither an inline value nor an entry here raises an error instead of
silently emitting an empty column.

This generic copy ships empty — fill the dict if you use the overlay style.
"""

DIRECTIONS = {
    # ("<university key>", "氏名"): "这个研究室实际在研究什么（1-2 句，中文）",
}
