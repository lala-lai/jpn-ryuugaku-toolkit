# -*- coding: utf-8 -*-
"""Applicant profile — **edit this file first**.

Everything downstream only reads ``APPLICANT``, ``CORE_LINE``, ``CORE_SIGNALS``
and ``DIRECTION_TIERS``. Every value below is a placeholder: replace it with your
own facts. Nothing here is sent anywhere by the scripts; it is only used to render
the 「申请人画像」 line and the ① tier table.

Rules that keep the profile honest:
  * ``CORE_LINE`` is display only. Keep it short.
  * ``DIRECTION_TIERS`` is the **only** source of dimension ①. Scores must cover
    5→1, and directions of the same priority must get the same score.
  * Never put an unverified achievement here. The email workflow reads this file
    and will treat it as fact.
"""

APPLICANT = {
    "name_zh": "{{姓名（中文）}}",
    "name_ja": "{{姓名（日文表记・姓 名 之间有空格）}}",
    "name_en": "{{NAME IN ROMAJI}}",
    "birth": "{{YYYY-MM-DD}}",
    "nationality": "{{国籍}}",
    "undergrad": "{{大学 学院}}（{{University, School}}）",
    "degree": "{{学位}}（预计 {{YYYY}} 年 {{M}} 月毕业）",
    "gpa": "{{GPA／排名／加权平均，注明出具单位}}",
    "publication": "{{论文题目, 会议・期刊 年份（作者位次・状态：已录用／已发表／在审）}}",
    "patents": "{{专利 N 项（申请中／已注册・发明人位次）}}",
    "internships": [
        "{{单位 起止：做了什么，可核验的数字}}",
    ],
    "language": "{{日语：现在水平・考试时间・目标等级}}／{{英语：考试时间或已取得分数}}",
    "funding": "{{自费／奖学金（写明是否已确定）}}",
    "goal": "{{以非学位生身份入学后升学位课程／直接报考学位课程…}}",
}

# What dimension ① is measured against (display only).
CORE_LINE = "{{第一优先方向}}（第一优先）／{{方向 B}} 与 {{方向 C}}（并列第二优先）"

# Shown in the rubric sheet; keep each line to one direction family.
CORE_SIGNALS = [
    "第一优先 {{方向 A}}：{{该方向的具体子领域}}",
    "并列第二优先 {{方向 B}}：{{具体子领域}}",
    "并列第二优先 {{方向 C}}：{{具体子领域}}",
]

# ① 的档位表。**这是「方向偏好」的唯一来源**：不要把多个可接受方向压进
# 一条 CORE_LINE——那会把并列第二优先的方向压成低分。分数必须覆盖 5→1，
# 同一优先级的方向给同一个 score（下例：并列第二优先的两项都是 3）。
# 换申请人时改这里 + CORE_LINE，然后**所有已建大学的 ① 都要重评**。
DIRECTION_TIERS = [
    {
        "label": "第一优先 {{方向 A}}",
        "score": 5,
        "rule": "研究室公开主线就是申请人最想做的方向，且能指出具体的子领域（不要写行业名）。",
    },
    {
        "label": "与第一优先相邻 {{方向 A'}}",
        "score": 4,
        "rule": "与第一优先共享对象或方法之一，有实质交叉，但不是主线。",
    },
    {
        "label": "并列第二优先 {{方向 B}}",
        "score": 3,
        "rule": "申请人明确表示同样接受的方向。",
    },
    {
        "label": "并列第二优先 {{方向 C}}",
        "score": 3,
        "rule": "与 {{方向 B}} 同优先级——**必须同分**。",
    },
    {
        "label": "相邻（方法论可迁移）",
        "score": 2,
        "rule": "方法可用，但对象不同；或只能在做中学。",
    },
    {
        "label": "无关",
        "score": 1,
        "rule": "与申请人主线无交集。",
    },
]
