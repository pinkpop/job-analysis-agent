# 职位需求与职业路径分析助手

**job-analysis-agent** · Analyze job description and find the trends

## 项目简介

这是一个基于 HelloAgents 的个人求职毕业设计。它要回答的问题是：在我选的时间段内，我选的地区和职位最常见的职责和资格要求是什么？目标公司的员工是怎样走到这个岗位的？对照自己的经历，哪些技能值得练，哪些案例值得写进 CV，哪些证书值得进一步了解？

**当前进度**：[main.ipynb](main.ipynb) 已有两个智能体，可以输入一段招聘文本，查看提取草稿和复核结果。持续检索、跨岗位统计、CV 对照和职业路径分析属于后续开发范围。

## 用户输入（计划功能）

| 输入项 | 示例 | 用途 |
| --- | --- | --- |
| 国家 | 澳大利亚 | 先选国家，城市留空时查看全国 |
| 城市（选填） | 墨尔本 | 从已选国家中选择城市，缩小到该城市 |
| 目标职位 | Business Analyst | 指定要研究的职位 |
| 相关职位名称、级别（选填） | Technical Business Analyst、Senior | 指定还想包含哪些职位或级别 |
| 最近多少天 | 14 | 默认 30，接受正整数。按招聘发布日期筛选；员工职业路径可以回溯更早的经历 |
| 目标公司（选填） | ANZ | 指定要研究哪家公司的职业路径，留空时查看跨公司案例 |
| 任职状态 | 现任、曾任 | 默认看现任，可改选曾任，也可两项都选。按符合公司、地区和目标职位的那段经历判断 |
| 自定义要求（选填） | 只看合同工岗位；重点比较 SQL 和 Power BI 是否被列为必备技能 | 可以用自己的话补充筛选条件，或提出特别想回答的问题 |

报告开头列出实际采用的条件。例如，“只看合同工”会缩小岗位样本；“重点比较 SQL 和 Power BI”会保留整个样本，并统计其中各有多少岗位提到这两项技能。

例如，选澳大利亚、Business Analyst 和 ANZ，城市留空，可以查看全澳范围内现任 ANZ BA 的职业路径。再选墨尔本和“曾任”，可以查看曾在 ANZ 墨尔本担任 BA 的人后来去了哪个岗位，包括在 ANZ 内部转岗的人。地区筛选依据是该段工作经历的地点。公司和任职状态仅用于职业路径分析。

## 核心功能与统计规则

| 功能 | 设计 |
| --- | --- |
| 岗位范围 | 按输入的地点、职位名称和级别检索。墨尔本 BA 示例包含 Business Analyst、Business Systems Analyst、Technical Business Analyst 及其 Senior 版本，Implementation Consultant 用于回溯职业路径。 |
| 最近发布的岗位 | 以发布日期筛选用户指定的最近 N 天，同一职位跨平台只计一次。首期报告展示本期常见要求。有两个相邻、等长且检索条件一致的时间段后，再展示占比变化。 |
| In-house 岗位 | 看实际服务对象。为所在组织的内部团队做项目可计入 in-house，包括猎头代招。为外部客户交付项目标为客户交付，描述含糊标为待确认。 |
| 职责与资格 | 保留招聘原句、岗位链接和发布日期。每项要求显示提及岗位数及该组岗位总数，同一岗位多次提到同一要求只计一次。证书分别统计必备和优先，保留原文供核对。 |
| 对照个人 CV | 把招聘要求与 CV 中具体做过的事配对。简历证据不足时，先问本人能否补充案例，再提出学习建议。 |
| 职业路径 | 根据目标公司和目标岗位筛选公开履历。墨尔本 BA 示例优先查看有企业软件实施经历、后来转入 in-house BA 的人。按时间记录转岗前后职责、资格及可查的获证时间，缺失项写“未说明”。 |

## 技术栈与工作流程

当前原型使用 Python 3.12、JupyterLab、python-dotenv 和 hello-agents 1.0.1，通过 HelloAgentsLLM 调用配置的 OpenAI 模型。提取智能体读原文，生成地点、必备技能和加分项草稿。复核智能体同时收到原文和草稿，逐项检查并给出依据。后续由 Python 对复核过的岗位记录去重、计数和计算占比。

## 快速开始

在本项目的终端中切到含有 main.ipynb 的 graduation-practice 目录。首次配置可执行以下命令；已有 .venv 时从第二行开始。

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install "hello-agents==1.0.1" python-dotenv jupyterlab ipykernel
```

Notebook 从**项目目录的上一级**读取 .env。已有配置可直接使用。首次配置时填写以下变量，模型名换成账户可访问的模型 ID。密钥只保存在本地。

```dotenv
LLM_API_KEY=你的_OpenAI_API_Key
LLM_MODEL_ID=你的模型ID
LLM_BASE_URL=https://api.openai.com/v1
```

在同一终端运行：

```bash
python -m jupyterlab main.ipynb
```

从上到下按 Shift + Enter。第一格显示 Python 路径，应指向项目的 .venv。第二格应显示已读取密钥为 True。随后两格各调用一次模型，分别打印草稿和复核结果，产生相应 API 用量。Notebook 使用 await 调用智能体的 arun 方法。

## 使用示例

把提取单元格中的 job_text 换成下面的练习文本，再依次运行提取和复核两格。

> Melbourne Senior Business Analyst. Facilitate stakeholder workshops. SQL is required. CBAP certification is desirable.

检查输出是否把 Melbourne 写为地点、SQL 写为必备技能、CBAP 写为加分项，并引用对应的英文原句。这段文字是教学样例。未来市场报告里的“3/20 个岗位优先考虑 CBAP”则应能展开对应的三条招聘原文。

## 案例验证 · 澳大利亚 FDE 技术要求

手工核对示例，查询条件为澳大利亚、城市留空、Forward Deployed Engineer、2026-11-09 至 2026-12-08。自定义问题为“客户实际要用到什么技术？”以下两个不同城市的岗位在这段时间内有招聘平台刊登记录。雇主首次发布日期尚未全部确认。

| 广告明确提及 | Snowflake · 悉尼 | Assignar · 布里斯班 |
| --- | --- | --- |
| SQL | ✓ 用 Python 和 SQL 构建数据方案 | ✓ 用 SQL 处理应用数据 |
| AI 智能体 | ✓ 构建企业 AI 系统与智能体 | ✓ 用 Claude API 调用工具 |
| 岗位侧重 | Python、Snowpark、Cortex | TypeScript、React、Next.js |

两条样本都提到 SQL 和智能体，具体实现随客户场景变化。表中同时包含候选人技能与团队使用的工具。可核对 [Snowflake 职位说明](https://builtinsydney.au/job/forward-deployed-engineer/12602951)、[Snowflake 刊登日期](https://jobsdato.com/job/forward-deployed-engineer-at-snowflake-6b0d40bb3a5cd5f41c0abe01)、[Assignar 招聘原文](https://assignar.breezy.hr/p/2d18cf6b86de-forward-deployed-engineer-brisbane)和 [Assignar 刊登记录](https://www.resumekart.com/jobs/role/forward-deployed-engineer/au)。

## 项目亮点与评估计划

同一项能力可以沿着“招聘要求 → 英文原句 → CV 经历”逐步核对。例如，主持需求工作坊和独立负责整个流程改造，可能都涉及 stakeholder management，但需要不同的经历作为依据。

计划手工标注一批普通和 Senior BA 广告，对照检查地点、级别、in-house 判断及证书要求。记录正确项数和检查项数，特别检查把“优先”误判成“必备”、把重复广告计入两次以及引用缺乏原文支持的情况。评估结果待实测。

## 开发与提交计划

1. 用真实招聘原文验证现有 Notebook 的提取和复核结果。
2. 接入用户输入的检索条件和岗位检索，保存来源与发布日期，按用户选择的天数生成报告。
3. 加入个人 CV 对照，再按公司筛选公开履历，验证转岗案例分析。
4. 提交前补齐 requirements.txt、.env.example、可复现的示例和实测结果。按课程约定放入 Co-creation-projects 下的“GitHub用户名-项目名称”目录，使用示例资料代替私人 CV。

当前为个人毕业设计。反馈问题时，可附上脱敏的输入、实际输出与预期结果。作者的公开署名及许可证在发布前确定。

参考与致谢：[Hello-Agents 第十六章](https://github.com/datawhalechina/hello-agents/tree/main/docs/chapter16) · [共创项目模板](https://github.com/datawhalechina/hello-agents/tree/main/Co-creation-projects/EXAMPLE-ProjectTemplate)

## 运行终端 MVP

从本目录运行。这个版本读取 JSON 招聘资料，筛选国家、城市、职位和天数，按招聘链接去重，生成带技术频次图和原文链接的 HTML。示例包含两份真实广告的简短摘录，只统计输入文本里出现的技能。联网检索、跨平台职位合并和员工职业路径属于后续版本。

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py --as-of 2026-12-08
open report.html
```

日期参数用于复现样例；省略时以今天为准。只看悉尼可以加 `--city Sydney`。按 examples/jobs.json 的格式把自己的资料放进 private/jobs.json，再传入 `--input private/jobs.json`。用 `--skills "SQL,Python,AWS"` 指定要统计的技术。

普通图表可离线运行。需要用 HelloAgents 回答自定义问题时，复制 .env.example 为本目录的 .env，填入自己的 Key 和可用模型 ID，再运行：

```bash
python app.py --as-of 2026-12-08 --question "两家公司的岗位分别提到什么技术？"
```

这个选项会把筛选后的岗位记录与问题发送给配置的模型，并产生 API 用量。

## 推送 GitHub

在 GitHub 创建空仓库（可选 Private），复制仓库 HTTPS 地址。下面命令在 graduation-practice 内执行，把占位地址替换为自己的仓库地址。GitHub 登录可用 gh auth login 或凭据管理器。

```bash
git add .gitignore .env.example README.md requirements.txt app.py examples/jobs.json main.ipynb
git diff --cached --stat
git commit -m "Add job analysis MVP"
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPO.git
git push -u origin main
```

若 Git 首次提交提示缺少作者身份，在本仓库运行 git config user.name 和 git config user.email，分别传入你的署名和 GitHub noreply 邮箱，再提交。
