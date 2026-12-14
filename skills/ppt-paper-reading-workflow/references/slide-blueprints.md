# Slide Blueprints & 16:9 Grid Specification

## 1. 16:9 Clean Geometry & Typography

- **Canvas**: `13.333 in × 7.500 in` (16:9 widescreen).
- **Margins**: Left/Right `0.60 in`, Top `0.40 in`, Bottom footer at `y = 7.05 in`.
- **Fonts**: `Microsoft YaHei` (Windows) / `PingFang SC` (macOS) / `Noto Sans CJK SC` (Linux), applied to both East Asian & Latin runs (`--font` overrides).
- **Typography Scale**:
  - Cover Title: `28 pt` Bold `#000000`
  - Cover Subtitle (English Title): `16 pt` `#333333`
  - Slide Action Title: `20 pt` Bold `#000000` (max 1–2 lines, with a `0.75 pt` `#CCCCCC` horizontal rule at `y = 1.12 in`)
  - Body Bullets (Level 1): `15 pt` `#000000` (sub-bullets `13.5 pt`)
  - Table Header: `12 pt` Bold `#000000`; Table Body: `11 pt` `#000000`
  - Figure Caption / Source Footer: `10.5 pt` `#444444`
- **Density Guardrails**:
  - Bullet slides: $\le 5$ top-level bullets, $\le 25$ words / $\le 40$ Chinese characters per bullet.
  - Figure + Text slides: $\le 4$ concise bullets in the text column.
  - Table slides: $\le 6$ columns and $\le 7$ data rows per slide (split across slides if larger).

---

## 2. Mode A: Single-Paper Deep Reading Blueprint (10–15 Slides)

| # | Recommended Layout | Slide Purpose & Content |
| :--- | :--- | :--- |
| 1 | `cover` | 中文汇报标题、英文原题、作者/期刊/年份、DOI/Zotero Key、汇报日期 |
| 2 | `bullets` | **研究背景与痛点**：领域现状、现有方法未解决的瓶颈（来源标注） |
| 3 | `bullets` / `figure_right` | **核心科学问题与本文假设**：1 句话定义问题 + 核心假设 |
| 4 | `table` / `bullets` | **相关工作定位**：本文与 2–3 类既有路线的关键差异 |
| 5 | `figure_left` / `figure_right` | **方法总体框架**：嵌入原文架构/流程框图 + 核心步骤拆解 |
| 6 | `bullets` / `table` | **关键技术细节 / 核心公式**：变量定义、物理/算法直觉、前提条件 |
| 7 | `table` / `bullets` | **实验 / 仿真设置**：样本/数据集、参数、对照组与评价指标 |
| 8–10 | `figure_left` / `two_figures` | **主要结果与图表证据审查**：每页 1–2 张高清原图 + 定量结论 + 误差棒/对照核查 |
| 11 | `summary` | **贡献与局限（Pass 3 批判）**：左栏“作者贡献与优势” vs 右栏“隐含假设/实验与复现缺口” |
| 12 | `bullets` | **与本课题关系及可迁移思路**：可直接复用点、注意事项、下一步验证实验 |
| 13 | `bullets` | **Q&A 与待补关键引文**：Pass 2 标记的 2–4 篇关键前置参考文献 |

---

## 3. Mode B: Literature Survey Blueprint (12–18 Slides)

| # | Recommended Layout | Slide Purpose & Content |
| :--- | :--- | :--- |
| 1 | `cover` | 综述主题标题、覆盖年份与文献规模、Zotero 合集名、日期 |
| 2 | `bullets` | **调研策略（Keshav Section 3）**：种子文献、共被引雪球路径与顶会/顶刊来源 |
| 3 | `figure_right` / `bullets` | **领域演化脉络与分类体系（Taxonomy）**：核心技术路线划分 |
| 4–5 | `table` | **多篇横向对比矩阵**：研究问题、核心方法、关键定量指标、主要边界 |
| 6–10 | `figure_left` / `figure_right` | **代表性工作拆解（3–5 篇）**：每篇 1 页，配关键原图 + 优缺点评价 |
| 11 | `summary` | **共性瓶颈与现有空白**：左栏“已达成共识” vs 右栏“未解决瓶颈” |
| 12 | `bullets` | **本课题切入点与后续阅读计划**：拟深挖的 Pass 3 目标文献 |

---

## 4. Speaker Notes Template

Every slide's `notes` field should follow this compact structure:
```text
[核心信息] 这一页要让听众记住的唯一结论。
[口述展开] 1) ... 2) ... 3) ...
[预期提问] 若老师/审稿人问及 XXX，依据原文 Section X / Fig. Y 应如何回应。
```
