# -*- coding: utf-8 -*-
"""Per-candidate lab size and member composition (optional overlay table).

Same rule as ``directions.py``: prefer an inline ``lab_size="..."`` on the
candidate dict. Unknown is written explicitly as 「未公开」 — never left empty,
because "no members listed" is itself a signal, not missing data.

This generic copy ships empty — fill the dict if you use the overlay style.
"""

LAB_SIZE = {
    # ("<university key>", "氏名"): "教授 N・准教授 N／修士 N・博士 N／中国 M・其它 P（中文）",
}
