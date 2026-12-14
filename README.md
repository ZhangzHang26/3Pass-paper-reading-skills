# 3Pass Paper Reading Skills

基于 S. Keshav 经典论文 ***How to Read a Paper***（三遍阅读法 Three-Pass Approach 与第 3 节文献综述法）构建的跨平台科研文献阅读 Agent Skills，打通 **本地/上传 PDF & Zotero 文献库 → 粗读（Pass 1）→ 精读（Pass 2）→ 深度批判复现（Pass 3）→ Zotero 深度同步 → 本地表格索引与裁图 → 按需 Word / 白底黑字 PPT 生成**。

适用于支持 `SKILL.md` 规范的 AI Agent（如 Google Antigravity、Claude Code、OpenAI Codex CLI 等）。

---

## 核心特性

1. **双 Skill 解耦设计**：
   - **`paper-reading-workflow`（主 Skill）**：常态下专注文献阅读、Zotero 同步、表格索引维护与按需 Word 导出，**不会**在普通读论文时擅自生成 PPT。
   - **`ppt-paper-reading-workflow`（子 Skill）**：仅在用户明确要求“制作/编辑汇报 PPT”时激活，输出**纯白底黑字、零美术渲染、图文清晰**的可编辑 `.pptx`（含单篇精读与多篇综述双模式、逐页演讲备注及自动版面审计）。
2. **严格遵照三遍阅读法与人工关口**：
   - **Pass 1（粗读）**：先读目录/标题/摘要/引言 + 结论 + 文献概览，输出 **Five Cs（5C）评估卡片**与学科分类，先展示完整评估再由你决定是否继续（Gate 1）。
   - **Pass 2（精读）**：先基于 Abstract / Introduction / Conclusion 提炼**关键问题与解决方法总览**（即使跳过 Pass 1 也能快速建立全局锚点），再按学科自适应清单拆解**设计动机、工艺/算法链路、逐图逐子图分析、权衡机理、误差棒核查与待补引文**（Gate 2）。
   - **Pass 3（深度精读）**：审稿级**虚拟复现**对照，定位参数/工艺外置缺口、质疑隐含假设并提炼课题迁移方向。
   - **Section 3 文献综述模式**：支持对 Zotero 合集或主题做“3–5 篇种子文献 → 共被引/活跃作者雪球 → 顶会/顶刊扩充 → 横向对比矩阵”批量梳理。
3. **Zotero 深度联动（单篇笔记唯一真相源）**：
   - 增量维护互斥阅读状态标签（`read/skip`、`read/pass-1`、`read/pass-2`、`read/pass-3`、`read/parked`、`read/need-bg`），不覆盖用户原有标签；
   - 写入单条渐进式 `[Three-Pass]` 子笔记（Child Note）；
   - 写入 **5 色语义 PDF 原文批注**（黄：核心结构/论点；绿：关键图表/公式框选；蓝：机理/待补引文；红：Pass 3 批判；紫：课题启发）。
4. **原生去 AI 腔笔记风格**：内置 `humanizer-zh` 学术写作约束，直接摆事实、参数、条件与证据来源标签（`来源:`、`图表证据:`、`推断:`、`建议:`），杜绝空泛套话与“里程碑/赋能”式夸大。
5. **本地跨论文表格资料库**：使用相对路径维护 `reading-index.md`（总表、5C 表、待补雪球引文表、横向对比矩阵）及 `assets/` PDF 高清裁图，方便坚果云 / Git / iCloud 多设备同步。

---

## 工作流概览

```mermaid
flowchart TD
    In["上传/本地 PDF 或 Zotero 条目/合集"] --> Pass1["Pass 1 粗读: 5C 评估卡片 + 学科分类"]
    Pass1 --> Gate1{"Gate 1 人工决策"}
    Gate1 -->|跳过/止步| Save1["同步 Zotero 标签与子笔记 + reading-index.md"]
    Gate1 -->|进入精读| Pass2["Pass 2 精读: 简要解析(问题+方法) -> 设计/工艺/逐图证据/引文"]
    Pass2 --> Sync2["Zotero 5色PDF批注 + 子笔记 + 裁切原图 assets/"]
    Sync2 --> Gate2{"Gate 2 人工决策"}
    Gate2 -->|止步/搁置/补背景| Save2["更新 Zotero 标签与本地索引表"]
    Gate2 -->|升级深度| Pass3["Pass 3 深度精读: 虚拟复现缺口 + 审稿批判 + 课题启发"]
    Pass3 --> Hub["Zotero 完整笔记 + reading-index.md"]
    Hub -.->|显式要求导 Word| Word["Word 精读报告 (.docx)"]
    Hub -.->|显式要求做 PPT| PPT["ppt-paper-reading-workflow: 白底黑字 .pptx + 版面审计"]
```

---

## 环境准备与安装

### 1. Python 依赖与系统工具
- **Python 3.10+**，安装脚本依赖：
  ```bash
  pip install -r requirements.txt
  ```
- **PDF 渲染工具 `poppler`（提供 `pdftoppm` / `pdfinfo` / `pdftotext`）**：
  - **Windows**：已装 TeX Live 通常自带；也可 `winget install oschwartz10612.Poppler` 或 `choco install poppler`
  - **macOS**：`brew install poppler`
  - **Ubuntu / Debian**：`sudo apt-get install poppler-utils`
- **Zotero MCP（推荐配合 [zotero-mcp](https://github.com/54yyyu/zotero-mcp)）**：
  - 如需使用 PDF 目录提取、图表区域识别及原生 PDF 批注功能，请为 `zotero-mcp-server` 安装 PDF 扩展（建议 `pymupdf<1.27` 以避免额外大型依赖）：
    ```bash
    pip install "zotero-mcp-server[pdf]"
    # 或精简安装：pip install "pymupdf>=1.24,<1.27"
    ```
  - **体验提示（Antigravity 用户）**：可在 `Settings → Permission Grants`（或 `/permissions`）中添加允许规则 `mcp(zotero/*)`，避免每次调用 Zotero 工具都弹窗确认。

### 2. 一键安装 Skills

克隆本仓库后运行对应平台的安装脚本（默认安装到 `~/.agents/skills`，可通过参数改到 `~/.claude/skills` 或 `~/.codex/skills`）：

- **Windows（PowerShell）**：
  ```powershell
  git clone https://github.com/ZhangzHang26/3Pass-paper-reading-skills.git
  cd 3Pass-paper-reading-skills
  .\install-skills.ps1
  # 安装到其他工具目录示例：.\install-skills.ps1 -TargetDir "$HOME\.claude\skills" -Force
  ```
- **macOS / Linux（Bash）**：
  ```bash
  git clone https://github.com/ZhangzHang26/3Pass-paper-reading-skills.git
  cd 3Pass-paper-reading-skills
  chmod +x install-skills.sh
  ./install-skills.sh
  # 安装到其他工具目录示例：./install-skills.sh --target ~/.claude/skills --force
  ```

---

## 使用示例

在对话中直接自然语言触发（或输入 `/paper-reading-workflow`）：

- **单篇文献三遍阅读**：
  > 用 `/paper-reading-workflow` 阅读我 Zotero 里的《Jet-enhanced manifold microchannels for cooling electronics up to a heat flux of 3,000 W cm−2》，并同步笔记与批注。
- **上传本地 PDF 阅读**：
  > 帮我用三遍阅读法粗读一下上传的这篇 PDF，先出 5C 评估卡片。
- **主题文献综述（Section 3）**：
  > 对我 Zotero 合集 `Microchannel-Cooling` 里的文献做一轮三遍法文献综述，建立横向对比矩阵与待补引文队列。
- **按需生成白底黑字精读 PPT**：
  > 基于刚才整理好的文献笔记和裁图，用 `/ppt-paper-reading-workflow` 生成一份 12 页白底黑字组会精读 PPT。

---

## 仓库目录结构

```text
3Pass-paper-reading-skills/
├── LICENSE
├── README.md
├── requirements.txt
├── install-skills.ps1
├── install-skills.sh
└── skills/
    ├── paper-reading-workflow/
    │   ├── SKILL.md
    │   ├── references/
    │   │   ├── pass-checklists.md       # 5C 量表与四类跨学科 Pass 2/3 检查清单
    │   │   ├── survey-workflow.md       # Keshav 第 3 节批量综述雪球流程
    │   │   └── zotero-sync-guide.md     # Zotero 读写、5色批注与标签规范
    │   ├── resources/
    │   │   └── reading-index-template.md
    │   └── scripts/
    │       ├── init_reading_hub.py      # 初始化本地资料库与幂等更新索引表
    │       └── crop_pdf_figure.py       # 基于 pdftoppm + Pillow 的高清裁图脚本
    └── ppt-paper-reading-workflow/
        ├── SKILL.md
        ├── references/
        │   └── slide-blueprints.md      # 单篇精读 / 多篇综述蓝图与 16:9 网格规范
        └── scripts/
            ├── build_clean_ppt.py       # 纯白底黑字 PPTX 构建器（跨平台字体自适应）
            └── audit_ppt_layout.py      # 版面重叠、图片比例、溢出与备注审计脚本
```

---

## 致谢与参考

- 方法论核心来自 S. Keshav, *How to Read a Paper*, ACM SIGCOMM Computer Communication Review, 37(3): 83–84, 2007.
- 中文去模板化写作约束参考了 [Humanizer-zh](https://github.com/op7418/Humanizer-zh) 的表达检查思路。
- 本项目采用 [MIT License](./LICENSE) 开源。
