---
name: paper-reading-workflow
description: >-
  Structured academic paper reading, note-taking, Zotero deep sync, and literature survey workflow based on S. Keshav's "How to Read a Paper" (Three-Pass Approach & Section 3 survey). Use when the user wants to skim (粗读 / Pass 1), deeply read (精读 / Pass 2), critically review or virtually re-implement (深度精读 / Pass 3) uploaded/local PDFs or Zotero library items, run a literature survey (文献综述), maintain a local Markdown reading-index table, crop PDF figures, or export Word reading reports. In routine reading/note sessions, do NOT generate PPT slides unless the user explicitly asks to create or edit a PPT (in which case delegate to the `ppt-paper-reading-workflow` sub-skill).
---

# Three-Pass Paper Reading & Note-Taking Workflow

A disciplined, evidence-grounded workflow implementing S. Keshav's **Three-Pass Approach** and **Section 3 Literature Survey** across uploaded/local PDFs and Zotero libraries.

## Core Principles

1. **Language & Terminology**: Write explanations, notes, and tables in Chinese while preserving English paper titles, technical terms, model/method names, formulas, variable symbols, software commands, and citations.
2. **Humanizer-zh Writing Discipline (Anti-Slop Style)**: Keep all notes, tables, and summaries concise, factual, and free of AI boilerplate (following `humanizer-zh`):
   - State exact mechanisms, numbers, conditions, and boundaries directly; delete empty praise and significance inflation ("里程碑", "显著突破", "极强说服力", "赋能").
   - Avoid filler openings/closings ("值得注意的是", "总而言之", "不仅……而且……" false contrasts), synonym stacking (e.g., three-part/four-character padding), excessive dashes, and "进行 + 动词" wordiness ("对……进行表征" → "表征……").
   - Preserve uncertainty, negative results, sample scope, and attribution strictly—never turn "可能/单芯片测量" into unqualified certainty; use bolding only for scan navigation, not decoration.
3. **Evidence Grounding & Labels**: Attach explicit source tags to every quantitative claim, formula, figure interpretation, or critique:
   - `来源: Section X, Fig. Y / Table Z, p. N` (direct text/data from paper)
   - `图表证据: Fig. X, p. N` (verified visually from cropped/zoomed figure)
   - `推断: ...` (analytical inference, e.g., unstated limitations)
   - `建议: ...` (actionable follow-up or relevance to user's topic)
   - Never fabricate DOIs, authors, page numbers, or experimental values; mark missing items `未在原文中明确给出`.
4. **Single-Paper Truth vs. Local Hub**:
   - **Zotero item** is the single source of truth for per-paper notes (`[Three-Pass] <Short Title>` Child Note), PDF annotations, and reading-progress tags.
   - **Local `reading-hub/<YYYY-MM-DD-topic>/`** stores the cross-paper Markdown table registry (`reading-index.md`), cropped figure assets (`assets/<citekey>/`), on-demand Word exports (`reports/`), on-demand PPTs (`slides/`), and fallback `notes/` ONLY if the user declines importing a local PDF into Zotero.
5. **Gate Presentation Rule (CRITICAL)**:
   - **NEVER call `ask_question` in the same turn before outputting the Pass 1 (5C) or Pass 2 results.** A blocking modal hides the assessment from the user.
   - Always output the complete, readable Pass 1 / Pass 2 report in chat first, and end the message with numbered plain-text options (`1 / 2 / 3 / 4`) so the user can review all evidence before deciding.
6. **PPT Boundary**: Routine reading sessions stop at notes and index updates. Only invoke `ppt-paper-reading-workflow` when the user explicitly requests creating or editing a PPT.

---

## Step 0: Intake, Deduplication, Write-Capability Check & Hub Init

1. **Detect Mode**:
   - **Literature Survey Mode** (user provides a Zotero collection, multiple papers, or asks for a topic survey/综述) → read [survey-workflow.md](./references/survey-workflow.md) and follow Section 3.
   - **Single-Paper Mode** → proceed below.
2. **Resolve Paper Source**:
   - **From Zotero**: Locate via `zotero_search_items`, `zotero_get_collection_items`, or `zotero_get_recent`. Inspect `zotero_get_item_metadata`, `zotero_get_item_children` (note PDF `attachment_key`), `zotero_get_notes`, and `zotero_get_annotations` to reuse existing progress.
   - **From Uploaded / Local PDF**: Extract title/DOI from the first 1–2 pages (`pdfinfo`/`pdftotext` or direct PDF inspection), then call `zotero_search_items` to check for duplicates.
     - If found in Zotero: reuse that item.
     - If not found: ask the user whether to import it into Zotero via `zotero_add_item(source=<abs_path>, if_exists="file")` to enable Zotero Child Notes & PDF annotations. If the user declines, mark status as `Local-Only` and store the single-paper note in `reading-hub/<topic>/notes/<citekey>.md`.
3. **Pre-check Zotero Write Capabilities** (before any write call):
   - Call `zotero_write_capabilities()`. If local writes are supported without a key, ask the user to switch to the Zotero desktop window first, then call `zotero_authorize_local_writes(app_name="Zotero MCP", timeout=45)` once (never retry in a loop). See [zotero-sync-guide.md](./references/zotero-sync-guide.md).
4. **Initialize Local Reading Hub**:
   - Run `python "<skill_dir>/scripts/init_reading_hub.py" init --root "<workspace>" --topic "<topic-slug>"` (or reuse the active session's `reading-hub/<YYYY-MM-DD-topic>/`).

---

## Pass 1: First Pass / 粗读 (5–10 min, Token-Saving Paged Read)

**Goal**: Get a bird's-eye view, evaluate the **Five Cs**, classify discipline, and decide whether to invest more time.

1. **Token-Saving Read Strategy** (NEVER dump full PDF text in Pass 1):
   - Try `zotero_get_pdf_outline(item_key=...)` first; if unavailable, extract headings via `pdftotext` on middle pages.
   - Read ONLY front pages (Title, Abstract, Introduction), section/sub-section headings, and tail pages (Conclusions + References overview) via `zotero_read_pdf_pages`.
2. **Output the Five Cs (5C) Card & Discipline Tag**:
   - **Category**: Paper type + **Discipline Class** (`实验/材料化学/生物` | `计算/算法/仿真` | `理论/方法学` | `综述`).
   - **Context**: Related papers and theoretical/experimental foundations.
   - **Correctness**: Do core assumptions appear valid?
   - **Contributions**: Main stated contributions.
   - **Clarity**: Writing quality and structural coherence.
   - **Recommendation**: Why to skip, stop at Pass 1, or proceed to Pass 2/3.
3. **Gate 1 — Plain-Text Decision Pause** (output 5C card FIRST, then list options):
   1. **跳过归档 (`read/skip`)** — Write brief 5C summary to Zotero Child Note, tag `read/skip`, upsert `reading-index.md`.
   2. **止步粗读 (`read/pass-1`)** — Save full 5C card to Zotero Child Note, tag `read/pass-1`, upsert `reading-index.md`.
   3. **进入 Pass 2 精读** — Continue to deep-detail Pass 2.
   4. **直通 Pass 3 深度精读** — For core/review-grade papers.

---

## Pass 2: Second Pass / 精读 (Deep Method Mechanics, Figures & Evidence)

**Goal**: Enable the reader to **thoroughly understand how every design, method, experiment, and figure works** (skipping only heavy formal proofs), not merely repeat abstract-level highlights.

1. **Load Checklists**: Read [pass-checklists.md](./references/pass-checklists.md) and [zotero-sync-guide.md](./references/zotero-sync-guide.md).
2. **Full Method & Visual Evidence Breakdown**:
   - Read all body sections + relevant Methods/Experimental/Model Setup sections carefully.
   - Visually inspect ALL main figures (render/crop via `zotero_get_page_layout` + `zotero_read_pdf_pages(format="image")` or `crop_pdf_figure.py` + `read_file`).
   - **Required Deep-Detail Pass 2 Output Sections**:
     0. **论文简要解析（关键问题与解决方法总览）**：置于 Pass 2 输出最前面。基于论文 **Abstract、Introduction 与 Conclusion** 提炼出“本文解决什么关键科学/工程问题 → 此前方案卡在哪里 → 本文核心解决方法与关键定量结果”，确保即使 Pass 1 未细读或直接跳入 Pass 2，也能先建立完整全局锚点。
     1. **设计动机与层级/模块逐一拆解（Design Rationale & Architecture）**：解释每一个结构层、算法模块或实验组件的物理/数学角色（“是什么 → 怎么工作 → 为什么这样设计、解决什么瓶颈”）。
     2. **制造/实现/实验与测试链路细节（Fabrication / Implementation / Setup）**：材料/尺寸/工艺步骤、测量传感器与标定方式、数据处理与核心公式（标明每个变量含义与单位）。
     3. **逐图逐子图深度解读（Figure-by-Figure & Subpanel Analysis）**：逐个说明 `Fig. 1a, 1b...` 到末图展现的现象、坐标轴/控制变量、关键数值、曲线拐点与反常表现（如尺度反转）及其背后机制。
     4. **方案对比、权衡与物理/算法机理（Comparisons, Trade-offs & Mechanism）**：如仿真流场/消融对比揭示的内部机理，以及性能增益与代价之间的 trade-off。
     5. **误差核查与待补未读关键引文（Error Check & Unread References）**：区分仪表误差与批次重复性，列出必须补读的参考文献及在 Zotero 中的查重状态。
3. **Deep Sync to Zotero & Local Hub**:
   - Check `zotero_get_annotations` first to avoid duplicate annotations.
   - **PDF Annotations** (`zotero_create_annotation` — requires `PyMuPDF` in `zotero-mcp-server`; if missing, inform user of `pip install "zotero-mcp-server[pdf]"` and keep exact page/quote anchors in Child Note):
     - `#ffd400` (Yellow): Core claims, problem statements, key design rationales (`text=`).
     - `#5fb236` (Green): Key figures, tables, equations (`rect=` from `zotero_get_page_layout`).
     - `#2ea8e5` (Blue): Unread key references, prerequisite concepts, mechanism definitions (`text=` or `note=`).
   - **Zotero Child Note** (`zotero_manage_note`): Create or incrementally update `[Three-Pass] <Short Title>` with the full deep-detail Pass 2 breakdown.
   - **Tags** (`zotero_update_item`): `add_tags=["read/pass-2"]`, `remove_tags=["read/pass-1"]` (preserve all existing user/topic tags).
   - **Crop Key Figures**: Save crisp PNGs to `reading-hub/<topic>/assets/<citekey>/figX.png` via `scripts/crop_pdf_figure.py`.
   - **Upsert Local Registry**: Run `scripts/init_reading_hub.py upsert` to update `reading-index.md`.
4. **Gate 2 — Plain-Text Decision Pause** (output full Pass 2 breakdown FIRST, then list options):
   1. **止步 Pass 2** — Sufficient for interested/adjacent papers.
   2. **补背景/引文后回看 (`read/need-bg`)** — Tag `read/need-bg`; optionally pull unread Zotero references next.
   3. **暂时搁置 (`read/parked`)** — Tag `read/parked`.
   4. **升级进入 Pass 3 深度精读** — Proceed to review-grade virtual re-implementation & critique.

---

## Pass 3: Third Pass / 深度精读 (Virtual Re-implementation & Critique)

**Goal**: Understand the paper in full depth as a peer reviewer or re-implementer.

1. **Virtual Re-implementation**:
   - Reconstruct the method/experiment/proof under the authors' stated assumptions and compare against the actual paper to expose hidden steps, unstated parameters, boundary assumptions, or SI dependencies.
2. **Rigorous Critique**:
   - Challenge every assumption in key claims; separate **Author-Stated Limitations** from **Inferred Gaps** (`推断:`), missing citations, and reproducibility bottlenecks; formulate presentation lessons & concrete **Future Work / Topic Relevance** (`建议:`).
3. **Deep Sync to Zotero & Local Hub**:
   - **PDF Annotations**: `#ff6666` (Red: weak assumptions, flaws, missing baselines/repro gaps), `#a28ae5` (Purple: reusable ideas, future work, link to user's topic).
   - **Zotero Child Note**: Append `## Pass 3` section to `[Three-Pass] <Short Title>`.
   - **Tags**: `add_tags=["read/pass-3"]`, `remove_tags=["read/pass-2", "read/pass-1"]`.
   - **Upsert Local Registry**: Update `reading-index.md`.

---

## Downstream On-Demand Handoffs

- **Word Report Export (`.docx`)**: When the user asks to export a Word reading report from the index/notes, fetch the full Zotero Child Note (`zotero_get_notes`) and local `assets/<citekey>/`, activate **`office-academic-skill`** if installed (or otherwise build a structured `.docx` directly via `python-docx` preserving source labels, equations, and cropped figures), save it under `reading-hub/<topic>/reports/`, and update `reading-index.md`.
- **PPT Creation / Editing (`.pptx`)**: ONLY when the user explicitly mentions creating, generating, or editing a PPT/slides, activate **`ppt-paper-reading-workflow`**.
