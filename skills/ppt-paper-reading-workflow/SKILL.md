---
name: ppt-paper-reading-workflow
description: >-
  On-demand companion sub-skill for generating or editing clean, white-background, black-text academic paper-reading and literature-survey PowerPoint (.pptx) decks. ONLY activate when the user explicitly requests creating, building, or editing a PPT/presentation/slides; never trigger during routine paper reading or note-taking.
---

# Paper Reading PPT Sub-Skill (Clean White-and-Black Academic Decks)

Generates or edits editable `.pptx` presentations directly from Zotero Three-Pass notes, `reading-index.md`, and cropped PDF figures—strictly using a **pure white background, black text, and zero artistic rendering**.

## Hard Visual Constraints

1. **White Background & Black Text Only**:
   - Slide background: `#FFFFFF` (pure white).
   - Primary text: `#000000` (pure black).
   - Secondary captions / source footers: `#444444` (dark gray).
   - Thin divider lines / table rules: `#CCCCCC` (light gray, $\le 1\text{ pt}$).
   - **Forbidden**: colored banners, gradients, background textures, drop shadows, rounded decorative cards, or ornamental shapes.
2. **Clarity & Layout Discipline**:
   - One core point per slide; use conclusion-driven **Action Titles** (e.g., “该方法在噪声条件下将误差降低 32%”，not “实验结果”).
   - Chinese prose with preserved English paper titles, technical terms, formulas, variable symbols, and citations; apply `humanizer-zh` style (direct factual phrasing, no hype/filler words like "里程碑/显著突破/值得一提的是", no stacked synonyms or "进行+动词" padding).
   - Figures must keep their exact original aspect ratio (never stretched) and include concise captions + source footers (`来源: Fig. X, p. Y`).
   - Every slide must include structured **Speaker Notes** (`notes`).

## Workflow

1. **Gather Grounded Content**:
   - Read the paper's `[Three-Pass]` Zotero Child Note (`zotero_get_notes`), local `reading-index.md`, and existing cropped figures in `reading-hub/<topic>/assets/<citekey>/`.
   - If a needed figure is not yet cropped, locate its box via `zotero_get_page_layout` and crop it using the sibling script in `paper-reading-workflow`:
     `python "<skills_root>/paper-reading-workflow/scripts/crop_pdf_figure.py" --pdf "<pdf_path>" --page <P> --rect <x,y,w,h> --out "<hub>/assets/<citekey>/figX.png"`
2. **Select Mode & Blueprint**:
   - Read [slide-blueprints.md](./references/slide-blueprints.md).
   - **Mode A (Single-Paper Deep Reading)**: 10–15 slides.
   - **Mode B (Literature Survey)**: 12–18 slides.
3. **Build `.pptx`**:
   - **Default (No custom template)**: Author a structured JSON slide specification (`slides.json`) matching the 7 layouts supported by `build_clean_ppt.py`, then run:
     `python "<skill_dir>/scripts/build_clean_ppt.py" --spec "<slides.json>" --out "<hub>/slides/<deck_name>.pptx"` (optionally pass `--font "PingFang SC"` on macOS or `"Noto Sans CJK SC"` on Linux)
   - **User-supplied `.pptx` template**: If the user explicitly provides a template `.pptx` to match or asks to edit an existing `.pptx`, use native slide cloning/editing (via `office-academic-skill` if installed, or `python-pptx`) while keeping content concise and figures undistorted.
4. **Mandatory Layout Audit**:
   - Run `python "<skill_dir>/scripts/audit_ppt_layout.py" --pptx "<hub>/slides/<deck_name>.pptx"`
   - Fix any `FAIL` or high-risk `WARN` (overlap, aspect-ratio distortion, text overflow, non-white fill, missing notes) and re-run until clean.
5. **Update Registry**:
   - Update the `本地资产` column in `reading-hub/<topic>/reading-index.md` with the generated `.pptx` path.
