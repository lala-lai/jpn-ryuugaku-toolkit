# jpn-ryuugaku-toolkit

**面向日本大学院（研究生／修士课程）申请的全流程 Agent Skills 工具包。**

把「调研教授 → 制作单教授调查报告 → 写套磁初信 → 写跟进信」拆成四个可单独加载的业务 skill，再由一个总控 skill 串成流水线；每一步都带证据闸门与交付标准。

[![GitHub](https://img.shields.io/badge/GitHub-Repository-181717?logo=github)](https://github.com/lala-lai-is-here/jpn-ryuugaku-toolkit)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Skills](https://img.shields.io/badge/skills-5-8A2BE2.svg)](plugin.json)
[![Docs](https://img.shields.io/badge/docs-中文-lightgrey.svg)](#)

---

## 目录

- [说在前面](#说在前面)
- [适合谁](#适合谁)
- [为什么需要它](#为什么需要它)
- [特性](#特性)
- [效果示例](#效果示例)
- [五个 skill](#五个-skill)
- [目录结构](#目录结构)
- [快速开始](#快速开始)
  - [1. 获取仓库](#1-获取仓库)
  - [2. 让 agent 发现 skills](#2-让-agent-发现-skills)
  - [3. 安装 Python 依赖（仅生成优先级表时需要）](#3-安装-python-依赖仅生成优先级表时需要)
- [用法](#用法)
  - [准备工作](#准备工作)
  - [建议用法](#建议用法)
  - [全流程（orchestrator）](#全流程orchestrator)
  - [单段用法](#单段用法)
- [工作流](#工作流)
- [依赖与兼容性](#依赖与兼容性)
- [设计原则](#设计原则)
- [定制](#定制)
- [贡献](#贡献)
- [隐私与合规](#隐私与合规)
- [许可证](#许可证)

---

## 说在前面

- 分开一个一个跑最好，不推荐直接走全流程skill，各环节之间的产出并不严格对应，需要人做关键决策。

- 可能存在文件路径混乱等问题，来不及修了

- 默认履历书和成绩证明书要有

- 初始情况下要提供履历书，履历书需要的信息见「申请人信息模板.md」，没有履历书的话直接填写模板即可

- 产出的文档均为markdown格式，最好有typora/vscode等markdown阅读/编辑器，typora下载出门左转咸鱼/anyway怎么下一下都可以，如果整不到的话右键打开方式选记事本，都能看反正。

- 可以二开，直接对接邮箱发送/到一定时间自动发送follow-up邮件/……，都可以开发，但要标出处

- 需要交流直接提issue/PR

- 不含研究计划书（无制作skill+邮件中未提及），有需要的自己在产出文档的基础上加，如果有长期使用需求可在本地对skill进行调整

- 驻波是工科生，对工科方向申请人的适配性会强一些



## 适合谁

- 没经验

- 日语没有上手到写邮件

- 想找现有策略参考一下

- 懒人
- ……



## 为什么需要它

申请日本大学院时，大多数人卡在四个地方：

1. **不知道某校到底收不收「研究生」**——制度名称因校而异，同名身份可能是两回事；
2. **筛教授靠关键词**——漏掉同一讲座的另一位教授，或者把方向无关的人排到前面；
3. **教授信息散在官网、KAKEN、论文和要项里**——看完仍回答不了「收不收我」「跟他做什么」「值不值得联系」；
4. **邮件写成了海投**——没读要项、把入学月份写错、把自己的不足主动罗列出来。

这个工具包把这四件事拆成可执行的步骤，并且给每一步加上**可自动校验的闸门**：没查到的标「未确认」，语言不合规范报错，主题方向／创造性／规模不过就返工，字数与附件对不上不能交付。

它不是模板合集，而是一套流程：**任何一步卡住，就停在那一步**，不要把缺口猜成结论。



## 特性

- **四个业务 skill + 一个总控**：整条流水线（`orchestrator`），或只筛教授（`research`）、只做单教授调查（`professor`）、只写初信（`email`）、只写跟进（`follow-up`）。
- **SKILL.md 标准格式**：每个 skill 一个目录、一份 `SKILL.md`，兼容任何按 Agent Skills 约定加载的工具。
- **证据可追溯**：优先级表每个分数都附理由与来源；教授报告的每条断言标 A/B/C/D，每条关联都填「差异」栏；表格叙述用中文，官方原文放进「」保留为证据。
- **报告是候选集，邮件是唯一解**：`professor` 先把研究方向、关联与唯一主题、发信时点定下来，`email` 只负责收敛后的那一封，避免写信时才现编主题。
- **硬闸门**：
  - `research` 排除条件不是低分，而是命中即出局的六类闸门（D1–D6）；
  - `professor` 的 A 级质量闸门不过不进入初信，主题必须通过方向／创造性／规模三重自检；
  - `email` 的 P1 十二项事实核验全过才动笔，P6 的 A 级全过才能交付；
  - `--check` 的「✖ 必须修」清零才算查完。
- **去标识化**：仓库中不含任何真实学校、教授、申请人数据，全部是占位符与抽象案例。
- **可扩展**：加一所大学 = 复制一份模板填数据；换申请人 = 改一个 `applicant.py`。



## 效果示例

以下示例图中涉及到的所有隐私信息均已厚码

**research**

所有的优先顺序表汇总

![1-优先顺序表-1](D:\留学（日本）\jpn-ryuugaku-toolkit\assets\1-优先顺序表-1.png)

单个优先顺序表-部分展示

筛选结论

![1-优先顺序表-2](D:\留学（日本）\jpn-ryuugaku-toolkit\assets\1-优先顺序表-2.png)

教授排序

![1-优先顺序表-3](D:\留学（日本）\jpn-ryuugaku-toolkit\assets\1-优先顺序表-3.png)

**professor**

![2-调查报告](D:\留学（日本）\jpn-ryuugaku-toolkit\assets\2-调查报告.png)

**email**

![3-套磁邮件](D:\留学（日本）\jpn-ryuugaku-toolkit\assets\3-套磁邮件.png)

**follow-up**

![4-follow-up邮件](D:\留学（日本）\jpn-ryuugaku-toolkit\assets\4-follow-up邮件.png)

**orchestrator**

产物大概就是其他四个skill串起来



## 五个 skill

| Skill | 作用 | 输出 | 什么时候加载 |
|---|---|---|---|
| [`orchestrator`](orchestrator/SKILL.md) | 总控：串联四个业务 skill，规定交接字段与闸门 | 一条完整流水线 | 要「从选学校到发信」整套走 |
| [`research`](research/SKILL.md) | 查制度路径、五维打分、硬性排除 | `优先顺序表/<大学名>.xlsx`＋候选短名单 | 只要筛教授、排优先级 |
| [`professor`](professor/SKILL.md) | 单教授纵深调查：招收四态、研究方向、关联与唯一主题、发信时点 | `<大学名>/<教授名>/<教授名>教授调查报告.md` | 教授已进短名单，要判断收不收、做什么、怎么发 |
| [`email`](email/SKILL.md) | 套磁初信（不提案型）P0→P7 | 「メール文面」文档（日文正文＋理由＋字数＋改訂メモ） | 教授已定、调查报告已定唯一主题，只写第一封 |
| [`follow-up`](follow-up/SKILL.md) | 第二封及以后：提醒、成绩、要项公布 | 跟进信（日文正文＋中文对译） | 初信已发，要写下一封 |



## 目录结构

```text
jpn-ryuugaku-toolkit/
├── plugin.json                  # 包清单：skill 列表、入口、依赖
├── LICENSE
├── README.md                    # 说明（本文件）
├── orchestrator/
│   └── SKILL.md                 # 全流程总控
├── research/
│   ├── SKILL.md
│   ├── references/
│   │   ├── surveying-a-university.md   # 13 项制度调查清单 + 13 个陷阱
│   │   ├── terminology-zh.md           # 中文书写规范与术语对照
│   │   ├── method.md                   # 评分标准来源
│   │   └── worked-examples.md          # 三个去标识化案例
│   └── scripts/
│       ├── screen.py                   # CLI：生成 xlsx
│       ├── rubric.py                   # 权重、档位、表格样式
│       ├── applicant.py                # 申请人画像（先改这个）
│       ├── directions.py / lab_size.py
│       └── universities/
│           ├── __init__.py
│           └── _template.py            # 新大学模板
├── professor/
│   └── SKILL.md                 # 单教授调查报告：Q1/Q2/Q3、主题与三重自检
├── email/
│   └── SKILL.md                 # 初信撰写流程
└── follow-up/
    └── SKILL.md                 # 跟进邮件模板
```



## 快速开始

### 1. 获取仓库

```bash
git clone https://github.com/lala-lai-is-here/jpn-ryuugaku-toolkit.git
cd jpn-ryuugaku-toolkit

# 不会用命令行的直接下压缩包
```

### 2. 让 agent 发现 skills

> 这个不同agent按自己的加载方式来就行
>
> 其实不加载也行，直接在prompt里显式指定要用哪个skill路径在哪也是可以的

加载器（Claude Code、DSH 等）按 `<root>/<name>/SKILL.md` 扫描，只扫一层。两种方式任选：

- **整包作一个 skill 根**：把仓库目录登记为自定义 skill 目录，五个 skill 一起出现；
- **只装需要的**：把 `research/`、`professor/`、`email/` 等子目录拷进已有的 skill 根。

`plugin.json` 是打包／分发用的清单，运行时加载的是 `SKILL.md`。

以dsh为例：

直接输入本地/github仓库路径在github桌面端/网页端安装skill

用dsh的技能管理插件进行管理（我没试过）

### 3. 安装 Python 依赖（仅生成优先级表时需要）

```bash
python -m pip install openpyxl
```



## 用法

### 准备工作

准备履历书，仓库里有模板「申请人信息模板.md」



### 建议用法

一个一个用，不直接使用全流程，但也不单独使用部分。

只是建议。



### 全流程（orchestrator）

在对话里说类似：

```
我想申请[学校名称]大学，个人信息在[履历书/申请人信息文件路径]，请用orchestrator技能生成所有所需文件。
```

`orchestrator` 会按六步推进：定输入 → `research` 筛选 → `professor` 单教授调查报告 → `email` 初信 → 发信与排期 → `follow-up`。每步都有通过条件，未过不进下一步。

### 单段用法

**research**

```
我想申请[学校名称]大学，个人信息在[履历书/申请人信息文件路径]，请用research技能调研该学校。
```

**professor**

```
我想调研[学校名称]大学[学部名称]学部的[教授姓名][头衔（如教授/副教授/……）]，个人信息在[履历书/申请人信息文件路径]，请用professor技能调研该教授。
```

**email**

```
# 如已使用professor技能生成调研报告
我的个人信息在[履历书/申请人信息文件路径]，根据[调研报告路径]，用email技能生成套磁邮件。
```

**follow-up**

```
# 如已使用professor技能生成调研报告&s使用email技能生成套磁邮件
我的个人信息在[履历书/申请人信息文件路径]，根据[调研报告路径]和[套磁邮件路径]，用follow-up技能生成follow-up邮件。
```



## 工作流

> AI写的，看看得了

```text
定输入
  └─> research（制度路径 → 硬闸门 → 五维打分）  ──> [--check 清零]
        └─> professor（单教授调查报告：Q1 招收 / Q2 方向与唯一主题 / Q3 发信时点）
              └─> [A 级质量闸门 · 方向／创造性／规模三重自检]
                    └─> email（P0→P7，A 级全过）
                          └─> 发信与排期
                                └─> follow-up（按排期写第二封及以后）
```

**交接契约**：

- `research` 交给 `professor` 候选短名单、每位候选的十项交接字段与来源、初步「不能声称的内容」清单、制度路径证据；
- `professor` 交给 `email` 报告 §7.2 指定的**唯一主题**（含 対象／困難／やり方、按年三档里程碑、「我不做什么」）、切入点论文、方向看板逐语、§5.3、发信「目标月／不晚于」，以及教授氏名・受入单位・官方邮箱・入学月・選考区分・出愿期间／内诺・副担当；
- `email` 交给 `follow-up` 六项（初信原文、发送日期、附件清单、身份、看板逐语、跟进排期）。

**不能跳过的链**：`research` 筛出候选后，先由 `professor` 产出调查报告，再由 `email` 动笔。报告是证据底稿，邮件是唯一解的收敛。



## 依赖与兼容性

| 项目 | 要求 |
|---|---|
| Python | 仅在生成 xlsx 时需要，另需 `openpyxl` |
| Agent 环境 | 支持 `SKILL.md`（Agent Skills 约定）的任意加载器 |
| 语言 | skill 正文为中文；`email`／`follow-up` 产出日文邮件正文 |



## 设计原则

- **硬闸门优先于分数**：命中排除条件直接出局，不参与排序；排除项必须附原文理由与替代路径。
- **不静默填补**：查不到就标「未确认」；代入中性值必须显式标注。
- **中文为主、原文为证**：表格叙述用中文，官方原文放进「」；「」外出现日文假名会被 `--check` 报错。
- **先有底稿，再写唯一解**：教授报告把招收、方向、主题、发信时点一次定清；邮件只收敛，不现编。
- **不海投、不夸大、不自用外泄**：第 2、3 段落必须教授专属；每条事实可核验；自用材料绝不随信发出。
- **删掉不实主张必须补上具体内容**：只做减法会把邮件掏空。
- **先定制度，再谈匹配**：目标身份在该校不成立时，教授方向的匹配度毫无意义。



## 定制

> 不懂的直接把需求给agent让它帮忙改

- **换申请人**：编辑 `research/scripts/applicant.py` 的 `APPLICANT`、`CORE_LINE`、`DIRECTION_TIERS`。档位必须覆盖 5→1，同一优先级同分；改完所有已建大学的 ① 都要重评。
- **加一所大学**：复制 `research/scripts/universities/_template.py` 为 `<key>.py`，按 `research/references/surveying-a-university.md` 调查。候选池必须来自全研究室全量枚举。
- **改评分权重**：默认不要改。确实要改，先改 `rubric.py` 的 `WEIGHTS` 并在 PR 里说明理由；更常见的正确解是改 `DIRECTION_TIERS` 的档位。
- **改报告结构与主题规则**：改 `professor/SKILL.md` §4、§5.1b、质量闸门与附录 A/B；改动规则时同步 `orchestrator/SKILL.md` 的 S2 通过条件。
- **改输出目录**：`research/scripts/screen.py` 的 `default_out()`。



## 贡献

欢迎 Issue 与 PR，尤其是：

- 新的学校制度案例（请先按 `research/references/surveying-a-university.md` 去标识化）；
- 对评分口径、教授报告规则、邮件规则的反例与修订；
- 英文文档与代码注释的校对。

提 PR 前请确认：改动涉及规则时，同步更新对应的 `SKILL.md` 与 `references/`。



## 隐私与合规

- 仓库内**不含**任何真实申请人的姓名、成绩、论文或联系方式，也不含已建大学的教授数据。
- `professor` 为通用版：学校、教授、申请人一律用占位符，历史案例只保留教训，不保留身份信息。
- 使用与提交时请勿写入真实个人信息、教授邮箱或附件；`.gitignore` 已排除 `添付/` 与生成的 `优先顺序表/`。
- 邮件中的事实（论文、成绩、经历）由使用者自行核验；本工具包不保证任何申请结果。



## 许可证

[MIT](LICENSE) © jpn-ryuugaku-toolkit contributors
