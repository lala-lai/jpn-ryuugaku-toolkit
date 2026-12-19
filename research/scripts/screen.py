# -*- coding: utf-8 -*-
"""Build the target-screening priority table for one university (or all).

Usage
-----
    python screen.py --list
    python screen.py --university <key>
    python screen.py --all
    python screen.py --university <key> --out "D:\\somewhere\\<key>.xlsx"

Output: one workbook per university, written to ``优先顺序表/<大学名>.xlsx``
next to the workspace root unless ``--out`` is given.

The unit of delivery is **one table per university**. Within a university every
candidate shares the same non-degree route, so the ranking is by the 5-dimension
score; the path coefficient is carried alongside only so results stay comparable
across universities.
"""

import argparse
import os
import re
import sys

# Windows consoles default to a legacy code page that cannot encode ✔/✖, which
# would turn a normal audit report into a UnicodeEncodeError. Reconfigure early;
# if the stream refuses, the report degrades to replacement characters instead.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

EV_ID_MARKERS = "①②③④⑤"

# ---------------------------------------------------------------------------
# Language gate.
#
# The deliverable is read by a Chinese speaker, so every explanatory field must
# be Chinese. Verbatim evidence has to stay in the source language (rewriting a
# quotation and still calling it 原文引用 would be fabrication), so Japanese is
# allowed *inside* 「」/『』 and forbidden everywhere else. Kana is the tell:
# kanji-only names such as 理工学研究科 read fine to a Chinese reader and
# are allowed, but hiragana/katakana outside quotes means an untranslated
# sentence reached the table. See research/references/terminology-zh.md.
# ---------------------------------------------------------------------------
KANA_RE = re.compile(r"[ぁ-ゖァ-ヺー]")
# Innermost quoted spans, removed repeatedly so that 『…「…」…』 nesting is handled
# and a quote inside a quote cannot leak its Japanese into the "outside" text.
QUOTE_INNER = re.compile(r"[「『][^「『」』]*[」』]")

PROSE_CAND = ("dept", "pos", "direction", "lab_size", "risk", "action", "mail_conf")
PROSE_EXCL = ("dept", "pos", "reason", "alt", "gate")


def strip_quotes(text):
    prev, t = None, str(text or "")
    while t != prev:
        prev = t
        t = QUOTE_INNER.sub("", t)
    return t


def kana_outside_quotes(text):
    return KANA_RE.findall(strip_quotes(text))


def _lang_problems(label, field, text):
    k = kana_outside_quotes(text)
    if not k:
        return None
    return (f"{label}：{field} 的「」引文之外有 {len(k)} 个日文假名"
            f"（例：{''.join(k[:12])}）——表格正文必须用中文，原文只可放在「」里"
            f"（见 research/references/terminology-zh.md）")


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from openpyxl import Workbook
from openpyxl.utils import get_column_letter

import rubric
from applicant import APPLICANT, CORE_LINE, CORE_SIGNALS
from universities import load, load_all


# --------------------------------------------------------------------------
def split_pos(pos):
    """Split a compound position string into (academic title, additional roles).

        '准教授'                          -> ('准教授', '')
        '教授／センター長'                 -> ('教授', 'センター長')
        '教授（研究推進部副部長・副CIO）'   -> ('教授', '研究推進部副部長・副CIO')

    The base academic title is everything before the first slash or bracket.
    Title is kept as its own column because it is one of the applicant's
    explicit selection criteria; additional roles stay separate so a long
    administrative role does not hide the rank.
    """
    head = re.split(r"[／/（(]", pos, maxsplit=1)[0]
    title = head.strip()
    extra = pos[len(head):].strip(" 　／/（）()").strip()
    return title, extra


def split_evid(evid):
    """Split a combined evidence string into one rationale per dimension.

    The past projects packed all five rationales into a single cell, e.g.
    '【①4】…【②3】…'. This pulls them apart so every score sits next to the
    reason for that score. Markers are ①-⑤, optionally written as 【①4】.
    A missing marker simply yields an empty rationale rather than an error.
    """
    found = sorted((evid.find(m), m) for m in EV_ID_MARKERS if evid.find(m) >= 0)
    out = {m: "" for m in EV_ID_MARKERS}
    for i, (start, marker) in enumerate(found):
        end = found[i + 1][0] if i + 1 < len(found) else len(evid)
        seg = evid[start:end]
        # drop this segment's own leading marker ('①…' or '【①4】…')
        seg = re.sub(r"^\s*[【\[]?\s*[①②③④⑤]\s*\d?\s*[】\]]?\s*", "", seg)
        # drop the NEXT segment's opening bracket, which sits before its marker
        seg = re.sub(r"\s*[【\[]\s*$", "", seg)
        out[marker] = seg.strip()
    return out


def build_records(uni):
    records = []
    coef_default = uni["nondegree"]["path_coef"]
    for c in uni["candidates"]:
        rec = dict(c)
        rec["coef"] = c.get("coef", coef_default)
        rec["base"] = rubric.score(c)
        rec["total"] = rec["base"] * rec["coef"]
        rec["tier"] = rubric.tier_for(rec["base"], c)
        rec["s3_flag"] = ("③未核实→以中性 3 代入（待验证）"
                          if c.get("s3_measured") is False else "")
        records.append(rec)
    records.sort(key=lambda x: (rubric.TIER_ORDER[x["tier"]], -x["base"], x["name"]))
    # Dense ranking: candidates with an identical score share a rank, so a table
    # built on thin evidence cannot fake a distinction that the data lacks.
    prev_score, prev_rank = None, 0
    for i, rec in enumerate(records, 1):
        if prev_score is not None and abs(rec["base"] - prev_score) < 1e-9:
            rec["rank"] = prev_rank
        else:
            rec["rank"] = i
            prev_rank, prev_score = i, rec["base"]
    return records


# --------------------------------------------------------------------------
def sheet_header(wb, uni, records):
    ws = wb.create_sheet("①筛选结论")
    rubric.set_widths(ws, [3, 28, 106])
    r = 1
    ws.cell(row=r, column=2,
            value=f'{uni["name_zh"]} — 非学位生（研究生）申请对象筛选').font = rubric.TITLE_FONT
    r += 1
    ws.cell(row=r, column=2,
            value=f'申请人画像：{APPLICANT["degree"]}　主轴：{CORE_LINE}').font = rubric.SUB_FONT
    r += 2

    ws.cell(row=r, column=2, value="本校的筛选结论").font = rubric.TITLE_FONT
    r += 1
    for title, body in uni.get("conclusion", []):
        c = ws.cell(row=r, column=2, value=title)
        c.font = rubric.SUB_FONT
        c.alignment = rubric.TOPLEFT
        v = ws.cell(row=r, column=3, value=body)
        v.alignment = rubric.WRAP
        v.font = rubric.Font(size=10)
        ws.row_dimensions[r].height = max(30, 15 * (len(body) // 50 + 1))
        r += 1

    r += 1
    ws.cell(row=r, column=2, value="怎么读这张表").font = rubric.TITLE_FONT
    r += 1
    how = [
        ("5 维得分", "①方向对口 .30／②招收证据・联系意愿 .20／③成果・场所等级 .15／④接收环境 .20／⑤硬性风险低 .15 "
                     "的加权平均。**校内排序用的就是这一列。**"),
        ("档位", "S ≥ 4.10（且证据置信度 ≥ 中、邮箱已确认）／A ≥ 3.50／B ≥ 2.90／C ≥ 2.30／D < 2.30／X 命中硬性闸门。"),
        ("路径系数", f'{uni["nondegree"]["path_coef"]:.2f}　＝「在该校取得非学位身份」这件事本身的制度成色'
                     f'（判定依据见「④制度路径」）。'),
        ("综合优先度", "5 维得分 × 路径系数。校内排序不使用它（同一所大学的系数相同），它只在**跨校比较**时才有意义。"),
        ("证据置信度", "高／中／低。③无实测数据时以中性值 3 代入，并在「③注记」列标出——该行得分会有 ±0.30 的浮动。"),
        ("职称", "单列，取「教授／准教授／助教」等基本职称；研究与行政兼职另放在「兼任・职务」列，"
                 "以免长兼职名把职级盖住。可按此列筛选排序。"),
        ("研究方向", "这个研究室**实际在研究什么**（1-2 句，日文官方术语原样保留）。"
                   "与①理由不同：①理由是「跟申请人多匹配」，这一列只讲研究内容。"),
        ("组规模・成员构成", "**信息列，不参与打分。** 见⑤评分标准页「为什么组规模不是评分维度」。"
                        "要「被亲自指导」就往小组挑，要「名额与同乡网络」就往大组挑——方向由你定，"
                        "表只负责把事实摆出来。"),
    ]
    for label, body in how:
        c = ws.cell(row=r, column=2, value=label)
        c.font = rubric.SUB_FONT
        c.alignment = rubric.TOPLEFT
        v = ws.cell(row=r, column=3, value=body)
        v.alignment = rubric.WRAP
        v.font = rubric.Font(size=10)
        ws.row_dimensions[r].height = max(28, 15 * (len(body) // 50 + 1))
        r += 1

    r += 1
    ws.cell(row=r, column=2, value="本次筛选的统计").font = rubric.TITLE_FONT
    r += 1
    counts = {}
    title_counts = {}
    for rec in records:
        counts[rec["tier"]] = counts.get(rec["tier"], 0) + 1
        t, _ = split_pos(rec["pos"])
        title_counts[t] = title_counts.get(t, 0) + 1
    stats = [
        ("候选（已评分）", f'{len(records)} 人　｜　' + "　".join(f'{t} {counts[t]}' for t in "SABCD" if t in counts)),
        ("职称分布", "　".join(f"{t} {c}" for t, c in sorted(title_counts.items(), key=lambda kv: -kv[1]))),
        ("硬性排除", f'{len(uni.get("excluded", []))} 人'),
        ("待确认事项", f'{len(uni.get("checks", []))} 项'),
        ("③以中性值代入的候选", "、".join(r["name"] for r in records if r["s3_flag"]) or "无"),
    ]
    for label, body in stats:
        c = ws.cell(row=r, column=2, value=label)
        c.font = rubric.SUB_FONT
        c.alignment = rubric.TOPLEFT
        v = ws.cell(row=r, column=3, value=body)
        v.alignment = rubric.WRAP
        v.font = rubric.Font(size=10)
        r += 1
    return ws


def sheet_ranking(wb, uni, records):
    ws = wb.create_sheet("②优先级表")
    headers = ["排名", "档位", "姓名", "English", "职称", "所属", "兼任・职务",
               "研究方向", "组规模・成员构成",
               "联系邮箱", "邮箱确认度",
               "①方向对口", "①理由", "②招收证据", "②理由", "③成果等级", "③理由",
               "④接收环境", "④理由", "⑤风险低", "⑤理由",
               "5 维得分", "路径系数", "综合优先度", "证据置信度",
               "主要风险", "建议动作", "③注记", "URL"]
    rubric.write_header(ws, headers)
    rows = []
    for rec in records:
        title, extra = split_pos(rec["pos"])
        why = split_evid(rec["evid"])
        rows.append([
            rec["rank"], rec["tier"], rec["name"], rec["en"], title, rec["dept"],
            extra or "", rec["direction"], rec["lab_size"], rec["email"], rec["mail_conf"],
            rec["s1"], why["①"], rec["s2"], why["②"], rec["s3"], why["③"],
            rec["s4"], why["④"], rec["s5"], why["⑤"],
            round(rec["base"], 2), rec["coef"], round(rec["total"], 2), rec["conf"],
            rec["risk"], rec["action"], rec["s3_flag"], rec["url"],
        ])
    rubric.write_rows(ws, rows, tier_col=2)
    rubric.set_widths(ws, [5, 6, 11, 17, 10, 30, 26, 52, 56, 28, 20,
                           7, 56, 7, 56, 7, 56, 7, 56, 7, 56,
                           9, 8, 10, 8, 40, 52, 18, 34])
    ws.freeze_panes = "D2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{len(rows) + 1}"
    return ws


def sheet_excluded(wb, uni):
    ws = wb.create_sheet("③硬性排除")
    rubric.write_header(ws, ["闸门", "姓名", "English", "所属", "职称", "邮箱",
                             "排除理由（基于原文・出处）", "替代路径", "URL"])
    rows = [[r.get("gate", "—"), r["name"], r.get("en", ""), r["dept"],
             split_pos(r["pos"])[0] if r["pos"] != "—" else "—",
             r["email"], r["reason"], r["alt"], r["url"]]
            for r in uni.get("excluded", [])]
    if not rows:
        ws.cell(row=2, column=1, value="本次调查未发现命中硬性闸门的候选")
        rubric.set_widths(ws, [20, 12, 18, 32, 20, 30, 76, 44, 34])
        return ws
    rubric.write_rows(ws, rows, tier_col=1)
    for ri in range(2, len(rows) + 2):
        ws.cell(row=ri, column=1).fill = rubric.TIER_FILL["X"]
    rubric.set_widths(ws, [20, 12, 18, 32, 20, 30, 76, 44, 34])
    ws.freeze_panes = "B2"
    return ws


def sheet_checks(wb, uni):
    ws = wb.create_sheet("⑥待确认清单")
    rubric.write_header(ws, ["#", "对象", "问询窗口", "需要确认什么", "为什么重要"])
    rows = [(i,) + tuple(c) for i, c in enumerate(uni.get("checks", []), 1)]
    rubric.write_rows(ws, rows)
    rubric.set_widths(ws, [5, 40, 34, 66, 58])
    ws.freeze_panes = "A2"
    return ws


# --------------------------------------------------------------------------
def build(uni, out_path):
    records = build_records(uni)
    wb = Workbook()
    wb.remove(wb.active)
    sheet_header(wb, uni, records)
    sheet_ranking(wb, uni, records)
    sheet_excluded(wb, uni)
    rubric.sheet_institution(wb, uni)
    rubric.sheet_rubric(wb)
    sheet_checks(wb, uni)
    # keep the promised ①-⑥ numbering contiguous
    wb._sheets = [wb["①筛选结论"], wb["②优先级表"], wb["③硬性排除"],
                  wb["④制度路径"], wb["⑤评分标准与出处"], wb["⑥待确认清单"]]
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    wb.save(out_path)
    return records


def default_out(uni):
    """Write to ``<plugin root>/优先顺序表/`` by default.

    ``__file__`` is ``<plugin>/research/scripts/screen.py``, so the plugin root
    is three levels up. Adjust this if the tables should land elsewhere.
    """
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(root, "优先顺序表", f'{uni["name_zh"]}.xlsx')


def audit(uni):
    """Report the evidence gaps in a university module.

    Catches the failure modes that make a screening table quietly untrustworthy:
    a high ② with no usable address, an imputed ③ nobody flagged, an excluded
    entry with no verbatim reason, an unchecked institution.
    """
    problems = []
    warns = []
    nd = uni["nondegree"]
    cands = uni["candidates"]

    # --- institution checklist coverage -------------------------------------
    labels = " ".join(f[0] for f in nd["fields"])
    for need in ("目标入口", "受入单位", "入学时期", "出愿期间", "出愿前提",
                 "费用", "奖学金", "问询窗口"):
        if need not in labels:
            warns.append(f'制度清单缺「{need}」（见 surveying-a-university.md 的 13 项）')
    if not nd.get("coef_reason") or nd["coef_reason"].startswith("（"):
        problems.append("path_coef 没有给出判定依据（coef_reason 为空或占位）")
    for k in ("master_language", "progression"):
        if str(uni.get(k, "")).startswith("（"):
            warns.append(f"{k} 仍是占位内容")

    if not cands:
        problems.append("没有任何候选人")
    if not uni.get("conclusion"):
        warns.append("conclusion 为空——交付物会缺「会改变计划的发现」")
    if not uni.get("checks"):
        warns.append("checks 为空——通常意味着未确认事项没有被记录")

    # --- per-candidate ------------------------------------------------------
    for c in cands:
        n = c["name"]
        ok = rubric.email_ok(c["mail_conf"])
        if c["s2"] >= 4 and not ok:
            problems.append(f"{n}：②={c['s2']} 但邮箱未确认——邮箱确认度与②矛盾")
        if not ok:
            warns.append(f"{n}：邮箱未确认/需自行挖掘，永久无法进入 S 档")
        if c.get("s3_measured") is False:
            warns.append(f"{n}：③以中性值 3 代入，实际值会带来 ±0.30 浮动")
        if len(c.get("evid", "")) < 40:
            warns.append(f"{n}：依据（evid）过短，难以追溯五个维度的来源")
        # Every dimension must carry its own reason, not just a score.
        why = split_evid(c.get("evid", ""))
        missing = [m for m in EV_ID_MARKERS if not why[m]]
        if missing:
            problems.append(f"{n}：缺少 {'、'.join(missing)} 的评分理由（每个维度都必须给出理由）")
        if not c.get("direction"):
            problems.append(f"{n}：缺少研究方向总结")
        if not c.get("lab_size"):
            problems.append(f"{n}：缺少组规模・成员构成（未知也要显式写「未公开」）")
        markers = dict(zip(rubric.DIM_KEYS, "①②③④⑤"))
        for d in rubric.DIM_KEYS:
            if c[d] >= 4 and markers[d] not in c.get("evid", ""):
                warns.append(f"{n}：{markers[d]}={c[d]} 但依据里没有对应的分项标注（{markers[d]}）")

    for e in uni.get("excluded", []):
        if not e.get("alt"):
            warns.append(f'{e["name"]}（排除）：未给出替代路径')
        if len(e.get("reason", "")) < 20:
            problems.append(f'{e["name"]}（排除）：理由过短，需要原文引用')

    names = [c["name"] for c in cands]
    dupes = {x for x in names if names.count(x) > 1}
    if dupes:
        problems.append("重复候选：" + "、".join(sorted(dupes)))

    # --- language gate ------------------------------------------------------
    # Only the first few hits per university are reported: one Japanese survey
    # produces dozens, and a wall of identical messages hides the real problems.
    lang = []
    for c in cands:
        n = c["name"]
        for f in PROSE_CAND:
            p = _lang_problems(n, f, c.get(f))
            if p:
                lang.append(p)
        why = split_evid(c.get("evid", ""))
        for m in EV_ID_MARKERS:
            p = _lang_problems(n, f"{m}理由", why[m])
            if p:
                lang.append(p)
    for e in uni.get("excluded", []):
        for f in PROSE_EXCL:
            p = _lang_problems(f'{e["name"]}（排除）', f, e.get(f))
            if p:
                lang.append(p)
    for row in uni.get("checks", []):
        for cell in row:
            p = _lang_problems(f'待确认「{str(row[0])[:18]}」', "单元格", cell)
            if p:
                lang.append(p)
    for title, body in uni.get("conclusion", []):
        p = _lang_problems(f'结论「{str(title)[:18]}」', "正文", body)
        if p:
            lang.append(p)
    for label, value in nd.get("fields", []):
        p = _lang_problems(f'④制度路径「{label}」', "内容", value)
        if p:
            lang.append(p)
    for key in ("master_language", "progression"):
        p = _lang_problems("④制度路径", key, uni.get(key, ""))
        if p:
            lang.append(p)

    if lang:
        problems.append(
            f"表格正文不是中文：共 {len(lang)} 处「」引文之外出现日文假名"
            f"（下面只列前 12 处；规范见 research/references/terminology-zh.md）")
        problems.extend(lang[:12])

    return problems, warns


def print_audit(uni):
    problems, warns = audit(uni)
    print(f'\n=== {uni["name_zh"]}（{uni["key"]}）审查')
    print(f'候选 {len(uni["candidates"])}　排除 {len(uni.get("excluded", []))}　'
          f'待确认 {len(uni.get("checks", []))}　路径系数 {uni["nondegree"]["path_coef"]:.2f}')
    if not problems and not warns:
        print("  ✔ 未发现缺口")
        return
    for p in problems:
        print(f"  ✖ 必须修：{p}")
    for w in warns:
        print(f"  ⚠ 提示：{w}")


def main():
    ap = argparse.ArgumentParser(description="屏幕筛选：为每所大学生成一张优先级表")
    ap.add_argument("--university", "-u", help="大学 key")
    ap.add_argument("--all", action="store_true", help="生成全部已登记的大学")
    ap.add_argument("--list", action="store_true", help="列出已登记的大学")
    ap.add_argument("--check", action="store_true",
                    help="只做证据缺口审查，不生成表格")
    ap.add_argument("--out", help="输出路径（仅配合 --university 使用）")
    args = ap.parse_args()

    if args.check:
        targets = list(load_all().values()) if not args.university else [load(args.university)]
        for uni in targets:
            print_audit(uni)
        return

    if args.list or (not args.university and not args.all):
        for k, u in load_all().items():
            print(f'{k:<16} {u["name_zh"]:<12} 路径系数 {u["nondegree"]["path_coef"]:.2f}　'
                  f'候选 {len(u["candidates"])}　排除 {len(u.get("excluded", []))}')
        return

    targets = list(load_all().values()) if args.all else [load(args.university)]
    for uni in targets:
        out = args.out if (args.out and not args.all) else default_out(uni)
        records = build(uni, out)
        print(f'\n=== {uni["name_zh"]} → {out}')
        print(f'{"排名":>4} {"档":<2} {"姓名":<12} {"①":>3}{"②":>3}{"③":>3}{"④":>3}{"⑤":>3} {"5维":>6} {"系数":>5} {"综合":>6}')
        for rec in records:
            flag = " *③未核实" if rec["s3_flag"] else ""
            print(f'{rec["rank"]:>4} {rec["tier"]:<2} {rec["name"]:<12} '
                  f'{rec["s1"]:>3}{rec["s2"]:>3}{rec["s3"]:>3}{rec["s4"]:>3}{rec["s5"]:>3} '
                  f'{rec["base"]:>6.2f} {rec["coef"]:>5.2f} {rec["total"]:>6.2f}{flag}')


if __name__ == "__main__":
    main()
