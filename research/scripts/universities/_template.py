# -*- coding: utf-8 -*-
"""COPY ME to screen a new university.

    1. cp _template.py <key>.py        (e.g. uni_a.py, uni_b.py)
    2. Fill in nondegree.fields from the university's OWN official pages.
       Before believing anything, read research/references/surveying-a-university.md —
       it lists the traps that produce a wrong plan.
    3. Fill in one dict per professor/lab in `candidates`.
    4. Run (from the plugin root):  python research/scripts/screen.py --university <key>

Rules that keep the output honest:
  * Every dimension score needs a source. If you cannot evidence ③, set
    ``s3_measured=False`` on that candidate — the builder will flag it and the
    reader will know it is a neutral 3, not a measurement.
  * Never invent a suggested contact. If no address is published, write
    ``（未确认／…）`` and start ``mail_conf`` with 未确认 — the candidate can then
    never reach S tier, which is correct: you cannot act on it.
  * Refusals go in `excluded` with the verbatim reason, never silently dropped.
  * Facts you could not confirm go in `checks`, not in `conclusion`.
"""

UNIVERSITY = {
    "key": "REPLACE_ME",                 # short ascii key, also the filename stem
    "name_zh": "××大学",
    "name_ja": "××大学",
    "aliases": ["…"],

    "nondegree": {
        # What is the non-degree status actually CALLED here, and does it exist?
        "status_name": "研究生（非学位）",
        "verdict": "成立／成立（功能替代）／制度不存在",
        # 1.00 = real research-student system open to a self-funded foreign
        #        bachelor's graduate
        # 0.85 = no such system, but a functionally equivalent route with precedent
        # 0.70 = route exists but constrained (CSC-only, MEXT-only, hard cap, no precedent)
        # 0.00 = no route, or closed to this applicant
        "path_coef": 1.00,
        "coef_reason": "…",
        "fields": [
            # ALWAYS start with these two. The user usually names an UNDERGRADUATE
            # department ("工学部 X学科 Y"); the intake unit for a research student
            # is a GRADUATE major, which may sit in a different graduate school
            # entirely. If they differ, say so in `conclusion` as well.
            ("目标入口（用户指定）", "学部 学科 方向 —— 逐字照抄用户的说法"),
            ("受入单位（大学院专攻）", "研究科 / 专攻 —— 已核实的研究生受入单位"),
            ("入学时期", "…（确认是否有 10 月入学，不要假设有）"),
            ("出愿期间", "…（写清是哪一年的实绩，未公布的要标注「未公布」）"),
            ("出愿前提条件", "…（是否必须先取得内诺／同意邮件？缺该材料会怎样？）"),
            ("在留资格", "…"),
            ("费用", "…"),
            ("奖学金", "…（非学位生是否被排除在留学生奖学金之外？）"),
            ("在籍期间", "…"),
            ("问询窗口", "…"),
        ],
    },

    "master_language": "…（笔试出题用什么语言？能否用英语应试？）",
    "progression": "…（研究生身份对学位课程入试有无加分／免除？在籍期间能否衔接？）",

    # 3-6 findings that would change the applicant's plan. Facts only, from
    # official sources. Unconfirmed items belong in `checks`.
    "conclusion": [
        ("…", "…"),
    ],

    "candidates": [
        dict(
            name="氏名", en="Romaji Name",
            dept="学院・系", pos="教授／准教授",
            # 研究方向总结：1-2 句，写清这个研究室实际在研究什么。
            # 不是「与申请人多匹配」——那是 evid ① 的职责。
            direction="研究室实际在研究什么。官方页面的关键词原样保留。",
            email="prof@example.ac.jp", mail_conf="明文公开（出处）",
            s1=3, s2=3, s3=3, s3_measured=True, s4=3, s5=3, conf="中",
            risk="…",
            action="…",
            # evid 必须用 ①-⑤ 五个标记分段，每段就是该维度的评分理由。
            # 构建器会把它拆成「①方向对口｜①理由｜②招收证据｜②理由｜…」的相邻列。
            evid="①方向对口的依据。②招收证据与联系规则的依据（引用官方原文）。③成果与场所等级。④接收环境（中国学生・外国人・指导时间）。⑤硬性风险",
            url="https://…",
        ),
    ],

    "excluded": [
        dict(name="氏名", en="Romaji Name", dept="…", pos="…", email="…",
             gate="D1 明确拒收", reason="原文引用", alt="替代路径", url="https://…"),
    ],

    # (对象, 问询窗口, 需要确认什么, 为什么重要)
    "checks": [
        ("…", "…", "…", "…"),
    ],
}
