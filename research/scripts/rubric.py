# -*- coding: utf-8 -*-
"""University-agnostic scoring rubric and workbook styling.

The five dimensions and the original weights come from an earlier project's
composite scorer:

    方向対口 .25 / 好套研究生 .25 / 成果等級 .15 / 録取環境 .20 / 硬性リスク .15

That calibration was made *inside a single faculty*, where direction fit barely
varied. Since this tool compares candidates across a whole faculty, direction fit
becomes the dominant discriminator, so ① is raised to .30 and ② lowered to .20.
That is the only deliberate change; see ``research/references/method.md`` for the
provenance of every criterion.
"""

from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

WEIGHTS = (0.30, 0.20, 0.15, 0.20, 0.15)
DIM_KEYS = ("s1", "s2", "s3", "s4", "s5")
DIM_LABELS = ("①方向对口", "②招收证据", "③成果等级", "④接收环境", "⑤风险低")

# Tier thresholds on the 5-dimension score.
TIER_S, TIER_A, TIER_B, TIER_C = 4.10, 3.50, 2.90, 2.30
TIER_ORDER = {"S": 0, "A": 1, "B": 2, "C": 3, "D": 4, "X": 5}

GATE_DEFS = [
    ("D1", "明确拒收", "任何声明不接收研究生的表述（「研究生の受け入れは行わない」「we do not accept research students」）"),
    ("D2", "不能作指导教员", "无独立研究室（特定教员/客员），或在官方研究指导名簿中未列为主担当"),
    ("D3", "时间窗冲突", "退休、停招或某个截止日期使「入学→学位课程」的链条断裂"),
    ("D4", "经费限定", "路径只对 MEXT/国费 或 CSC 受给者开放"),
    ("D5", "非学位路径关闭", "教授明确拒绝该特定非学位身份（如科目等履修生）"),
    ("D6", "方向不适", "研究方向与申请人主线无站得住的关联——重罚降级而非排除"),
]


def email_ok(mail_conf):
    """An unconfirmed address cannot be an S-tier action item."""
    return not (mail_conf.startswith("未确认") or mail_conf.startswith("需自行"))


def score(cand):
    return sum(w * cand[k] for w, k in zip(WEIGHTS, DIM_KEYS))


def tier_for(total, cand):
    if total >= TIER_S and cand.get("conf") in ("高", "中") and email_ok(cand["mail_conf"]):
        return "S"
    if total >= TIER_A:
        return "A"
    if total >= TIER_B:
        return "B"
    if total >= TIER_C:
        return "C"
    return "D"


# --------------------------------------------------------------------------
# Workbook styling
# --------------------------------------------------------------------------
HDR_FILL = PatternFill("solid", fgColor="1F3864")
HDR_FONT = Font(bold=True, color="FFFFFF", size=10)
TITLE_FONT = Font(bold=True, size=14, color="1F3864")
SUB_FONT = Font(bold=True, size=11, color="1F3864")
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
TIER_FILL = {
    "S": PatternFill("solid", fgColor="C6E0B4"),
    "A": PatternFill("solid", fgColor="DDEBF7"),
    "B": PatternFill("solid", fgColor="FFF2CC"),
    "C": PatternFill("solid", fgColor="FCE4D6"),
    "D": PatternFill("solid", fgColor="F2F2F2"),
    "X": PatternFill("solid", fgColor="FFC7CE"),
}
WRAP = Alignment(wrap_text=True, vertical="top")
TOPLEFT = Alignment(vertical="top", horizontal="left")


def write_header(ws, headers, row=1):
    for c, h in enumerate(headers, 1):
        cell = ws.cell(row=row, column=c, value=h)
        cell.fill = HDR_FILL
        cell.font = HDR_FONT
        cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        cell.border = BORDER
    ws.row_dimensions[row].height = 34


def set_widths(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w


def write_rows(ws, rows, start=2, tier_col=None):
    for ri, row in enumerate(rows, start):
        for ci, val in enumerate(row, 1):
            cell = ws.cell(row=ri, column=ci, value=val)
            cell.alignment = WRAP
            cell.border = BORDER
            cell.font = Font(size=10)
        if tier_col is not None:
            t = row[tier_col - 1]
            if t in TIER_FILL:
                for ci in range(1, len(row) + 1):
                    ws.cell(row=ri, column=ci).fill = TIER_FILL[t]


# --------------------------------------------------------------------------
# Shared sheets
# --------------------------------------------------------------------------
def sheet_rubric(wb):
    from applicant import CORE_LINE, CORE_SIGNALS
    try:
        from applicant import DIRECTION_TIERS
    except ImportError:  # older applicant.py without the tier model
        DIRECTION_TIERS = []

    ws = wb.create_sheet("⑤评分标准与出处")
    r = 1
    ws.cell(row=r, column=1, value=f"评分基准（① 以「{CORE_LINE}」为主轴）").font = TITLE_FONT
    r += 1
    write_header(ws, ["维度", "权重", "5 分的标准", "1 分的标准", "在过往项目中的出处"], row=r)
    r += 1
    rubric = [
        ("①方向对口", "0.30",
         "第一优先方向直接对口：研究室公开主线就是申请人最想做的具体子领域；"
         "或相邻方向且交叉证据充分（共享对象、共享方法、同一类问题）",
         "与申请人的第一优先、并列第二优先都无交集",
         "过往项目的「①方向対口」（原权重 .25）。"
         "现按申请人指定的优先级重定义为档位，见下方匹配档位表"),
        ("②招收证据・联系意愿", "0.20",
         "官网明确写出接收研究生／非学位生，且明文欢迎出愿前联系（邮箱公开、规则清晰）",
         "没有可用邮箱，或完全没有判断接收可能性的信息",
         "过往项目的「②好套研究生」（原权重 .25）。该项目事后又以「研究生招收证据」为第一排序键重排过一次，此知见被吸收"),
        ("③成果・场所等级", "0.15",
         "近 3 年有多篇顶会（下文为举例，按申请人所在领域替换：NeurIPS/ICML/ICLR/USENIX Security/S&P/NDSS/CCS/STOC/POPL 等）",
         "近 3 年的成果在公开页面无法确认，或仅有国内研究会・地区会议",
         "过往项目的「③成果等級」（原权重 .15）与其场所等级判定基准"),
        ("④接收环境", "0.20",
         "有多名中国学生・研究者在籍记录，英语可开展研究指导，指导时间有保障",
         "学生信息不公开，且无中国人・外国人接收记录",
         "过往项目的「④録取環境」（原权重 .20），并整合「中国学生先例」「学生总数」两类列"),
        ("⑤硬性风险低", "0.15",
         "退休・截止・经费・联系路径均无制约",
         "即将退休、停止招生、明确谢绝自费生、仅有研究室公用邮箱等",
         "过往项目的「⑤硬性リスク」（原权重 .15），并整合退休信息与「网站更新」列"),
    ]
    write_rows(ws, rubric, start=r)
    r += len(rubric) + 2

    if DIRECTION_TIERS:
        ws.cell(row=r, column=1, value="① 匹配档位（由 applicant.py 的 DIRECTION_TIERS 定义；同一优先级同分）").font = TITLE_FONT
        r += 1
        write_header(ws, ["档位", "①分数", "判定（典型特征）"], row=r)
        r += 1
        write_rows(ws, [(t["label"], t["score"], t["rule"]) for t in DIRECTION_TIERS], start=r)
        r += len(DIRECTION_TIERS) + 2

    ws.cell(row=r, column=1, value="档位（按 5 维得分的加权平均）").font = TITLE_FONT
    r += 1
    write_header(ws, ["档位", "条件", "含义", "行动"], row=r)
    r += 1
    tiers = [
        ("S", "≥ 4.10，且证据置信度 ≥ 中，且邮箱已确认", "方向、招收证据、成果三者同时成立", "立即联系，作为主攻"),
        ("A", "≥ 3.50", "明显值得联系，但存在一处短板", "本轮联系"),
        ("B", "≥ 2.90", "有条件地值得联系", "备选，视前两档结果而定"),
        ("C", "≥ 2.30", "勉强相关", "仅在与方向无关的场合保留"),
        ("D", "< 2.30", "基本不相关", "不联系"),
        ("X", "命中硬性闸门", "制度上无法作为指导教员接收", "不联系，见「③硬性排除」"),
    ]
    write_rows(ws, tiers, start=r)
    r += len(tiers) + 2

    ws.cell(row=r, column=1, value="职称（教授／准教授／助教）如何进入评价").font = TITLE_FONT
    r += 1
    write_header(ws, ["情形", "当前处理", "说明"], row=r)
    r += 1
    title_rules = [
        ("助教・非独立指导教员", "**硬性闸门 D2，直接排除**",
         "助教通常不独立招生，不能作为主指导教员报考，因此不进入排序。"),
        ("准教授 vs 教授（小组名额）", "反映在「⑤风险低」",
         "小组・新设研究室的接收名额通常更少，已在⑤中扣分。"),
        ("教授兼任重职（学院长・副校长・中心主任等）", "反映在「⑤风险低」",
         "行政负荷会挤压指导时间。兼职名放在「兼任・职务」列，不掩盖职级。"),
        ("把职称本身作为独立评分维度", "**当前未做**",
         "本表只把职称作为一列展示（可按此筛选）。若要把「教授优先」之类写成独立权重，"
         "需要你给出方向和权重后修改 rubric.py 的 WEIGHTS，不擅自改动评分表。"),
    ]
    write_rows(ws, title_rules, start=r)
    r += len(title_rules) + 2

    ws.cell(row=r, column=1, value="表格正文的语言（强制：中文）").font = TITLE_FONT
    r += 1
    write_header(ws, ["写什么", "怎么写", "为什么"], row=r)
    r += 1
    lang_rules = [
        ("研究方向・五维理由・风险・建议动作・组规模", "**中文**",
         "读者是中文使用者。满屏日文长句会被直接跳过，表就失去了决策功能。"),
        ("机构名・专攻名・中心名・职称", "**中文**（对照表见 research/references/terminology-zh.md）",
         "片假名名称（コンピュータ科学専攻）不译则中文读者读不出意思；"
         "职称译成中文后 D2 闸门按「助教／特任／客座／连携」判定，误译会导致漏判。"),
        ("人名・会议名・期刊名・论文标题・基金号・数字・日期・URL", "**原样**，不译",
         "这些是检索键。译了就第三方无法核实，也断了复核的线索。"),
        ("引用官方原文作证据", "用「」包住原文（可保留日文），前后用中文说明它证明了什么",
         "把日文原句改写成中文再当「原文引用」＝伪造证据。规则是「中文为主，原文为证」。"),
        ("「」之外出现日文假名", "**✖ 必须修**（`--check` 的语言闸门）",
         "「」之外还有假名，说明有一句日文没译，直接送到了读者面前。"
         "纯汉字不算假名，所以「理工学研究科」不译也不报错。"),
    ]
    write_rows(ws, lang_rules, start=r)
    r += len(lang_rules) + 2

    ws.cell(row=r, column=1, value="为什么组规模不是评分维度").font = TITLE_FONT
    r += 1
    write_header(ws, ["问题", "结论", "理由"], row=r)
    r += 1
    size_rules = [
        ("大组和小组成员，哪个更容易回信？",
         "**没有单向答案，所以不给分**",
         "两个方向各有代价：大组 PI 忙、注意力被 30-40 人分摊，但名额多、有成熟的接收流程与外籍学生网络；"
         "小组 PI 亲自读信可能回得快，但名额少、且多一个需要指导的研究生对他是额外负担。"
         "给一个单向分数等于编造一个并非成立的结论。"),
        ("那它和④接收环境重合吗？",
         "**正相关，但明确不一致**",
         "④衡量的是「中国・国际成员是否存在 + 指导时间可得性」，它由**成员国籍构成**驱动，而不是人数。"
         "实测反例：某研究组人数很少却 ④=4（组内有海外交流学生），另一组规模很大却 ④=3（中国成员少）。"
         "所以两者不是同一件事——但也正因为不一致，**单独给组规模打分只会引入噪声，而不是引入信息**。"),
        ("那这一列怎么用？",
         "**信息列，自行筛选**",
         "想要「被亲自指导、沟通成本低」→ 往小组挑（4-12 人的组）。"
         "想要「名额余量、同乡与前辈网络」→ 往大组挑（20-40 人的组）。"
         "未知的已显式写「未公开」——那不一定是数据缺失，而常常是研究室本身不公开成员名单，"
         "这本身也是一个信号（招生意愿低／组内没有需要对外展示的规模）。"),
        ("要不要做成独立权重？",
         "**当前未做，可按需加**",
         "若你要「优先大组」或「优先小组」，给出方向与权重即可加入 `rubric.py` 的 WEIGHTS，"
         "或按候选人用 `coef` 微调。评分表不擅自改。"),
    ]
    write_rows(ws, size_rules, start=r)
    r += len(size_rules) + 2

    ws.cell(row=r, column=1, value="硬性闸门（不以得分判定，直接排除）").font = TITLE_FONT
    r += 1
    write_header(ws, ["代号", "闸门", "判定"], row=r)
    r += 1
    write_rows(ws, [list(g) for g in GATE_DEFS], start=r)
    set_widths(ws, [26, 12, 62, 62, 62])
    return ws


def sheet_institution(wb, uni):
    """The Stage-0 findings for this one university."""
    nd = uni["nondegree"]
    ws = wb.create_sheet("④制度路径")
    set_widths(ws, [22, 104])
    r = 1
    ws.cell(row=r, column=1, value=f'{uni["name_zh"]} — 非学位路径的调查结果').font = TITLE_FONT
    r += 2
    rows = [
        ("身份名称", nd["status_name"]),
        ("路径是否存在", nd["verdict"]),
        ("路径系数", f'{nd["path_coef"]:.2f}　（判定依据：{nd["coef_reason"]}）'),
    ]
    rows += [tuple(f) for f in nd["fields"]]
    rows.append(("硕士入试的语言门槛", uni["master_language"]))
    rows.append(("与学位课程的衔接", uni.get("progression", "—")))
    for label, value in rows:
        c = ws.cell(row=r, column=1, value=label)
        c.font = SUB_FONT
        c.alignment = TOPLEFT
        v = ws.cell(row=r, column=2, value=value)
        v.alignment = WRAP
        v.font = Font(size=10)
        ws.row_dimensions[r].height = max(28, 15 * (len(str(value)) // 60 + 1))
        r += 1
    return ws
