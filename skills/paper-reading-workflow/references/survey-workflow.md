# Section 3: Literature Survey Workflow (Keshav Three-Pass Survey)

Use this procedure when the user wants to survey a new/unfamiliar field, process a Zotero collection of papers, or synthesize multiple uploaded PDFs.

## Step 1: Seed Pool & Survey Check (3–5 Recent Papers)
1. Collect 3–5 recent representative papers from the target Zotero collection or user-provided PDFs/keywords.
2. Run **Pass 1 (5C)** on each seed paper and read their **Related Work** sections.
3. **Shortcut Check**: If a recent, high-quality **survey/review paper** is cited in their Related Work:
   - Inform the user immediately; offer to read that survey first via Pass 1 + Pass 2 before expanding further.
4. Upsert all seed papers into `reading-hub/<topic>/reading-index.md` (Tables 1 & 2).

## Step 2: Snowballing Shared Citations & Key Researchers
1. Scan the bibliographies and Related Work of the seed papers to extract:
   - **Shared citations** (papers cited by $\ge 2$ seed papers — likely foundational works).
   - **Repeated author names** (active leading researchers in the area).
2. Record these candidates in **Table 3 (`待补背景与雪球引文清单`)** of `reading-index.md`, marking whether each is already in Zotero (`zotero_search_items`).
3. Present the high-priority candidate list to the user and ask which ones to pull into the reading pool (or fetch via Zotero / `paper-lookup` if available).

## Step 3: Top Venues Scan & Batch Pass 2 Synthesis
1. From the key researchers' recent publications, identify the **top conferences/journals** in the field and scan recent proceedings/issues (if provided by user or Zotero).
2. Run **Pass 2** across the selected core papers + foundational papers (iterating if they all share another key uncited prerequisite).
3. Sync each paper's Pass 2 notes, 5-color PDF annotations, and `read/pass-2` tags to Zotero, crop key comparison figures to `assets/<citekey>/`, and fill **Table 4 (`多篇横向对比矩阵`)** in `reading-index.md`:
   - Research Question
   - Core Method / System
   - Key Quantitative Results (with evidence labels)
   - Relative Advantages
   - Main Limitations / Boundary Conditions
   - Relevance to User's Topic

## Gate & Downstream Options
After finishing the Synthesis Matrix, present the landscape summary and let the user choose:
- Deep-dive **Pass 3** on 1–2 closest competitor papers;
- Export a Word synthesis report via `office-academic-skill`;
- (Only if explicitly requested by user) Build a clean white-background literature survey PPT via `ppt-paper-reading-workflow`.
