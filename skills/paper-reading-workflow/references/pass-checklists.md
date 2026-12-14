# Three-Pass Checklists & Discipline-Adaptive Rubrics

## 1. Pass 1: Five Cs (5C) Evaluation Rubric

Score each dimension `高 / 中 / 低` (or `1-5`) with a concise 1–2 sentence justification:

| Dimension | Key Questions | Stop / Caution Signals |
| :--- | :--- | :--- |
| **Category** | What type of paper is this? (Measurement, system/prototype, experimental material/bio, algorithm/simulation, theory, survey) | Unclear contribution type or pure incremental engineering without generalizable insight. |
| **Context** | Which prior papers is it built on? What theoretical/experimental bases are used? | Relies on outdated baselines or ignores dominant paradigms in the field. |
| **Correctness** | Do the stated assumptions and methodology appear valid at a glance? | Physically/mathematically implausible claims or obvious confounding factors. |
| **Contributions** | What are the paper's main contributions? Can they be stated in 1–2 sentences? | Vague claims ("we propose a novel framework") without measurable delta. |
| **Clarity** | Is the paper well-written, with coherent section titles and readable figures? | Poorly structured abstract/headings; reader cannot grasp the gist in 5 minutes. |

---

## 2. Deep-Detail Pass 2 Standard (Mandatory Depth Floor)

Pass 2 must NOT stop at high-level metrics. Always open with a self-contained overview and then cover all 5 depth pillars (adapting specifics to the paper's discipline below):
0. **Brief Paper Synthesis (Core Problem & Solution Overview)**: Placed at the very beginning of Pass 2 output. Synthesize from the paper's **Abstract, Introduction, and Conclusion** what core problem the paper tackles, where prior approaches fall short, and what solution and headline outcome the paper delivers—so Pass 2 remains self-contained even if Pass 1 was skipped or lightly skimmed.
1. **Design Rationale ("Why" behind every component)**: Explain what bottleneck each layer/module/step targets and how the parts couple together.
2. **Implementation / Fabrication / Formula Chain**: Step-by-step build/training/measurement pipeline, exact variable definitions, units, calibration, and data-reduction equations.
3. **Subpanel-by-Subpanel Figure Analysis**: Inspect every subpanel (`a, b, c...`) of main figures—axes, units, controls, curve trends, inflection points, anomalies (e.g., scale inversions), and underlying physical/mathematical causes.
4. **Design Trade-offs & Mechanistic Evidence**: How simulations, ablations, or control comparisons isolate the mechanism and expose trade-offs (e.g., thermal gain vs pressure drop or accuracy vs cost).
5. **Error Bar Audit & Snowball References**: Distinguish instrument/propagation error vs batch/replicate SD; list unread prerequisite papers.

---

## 3. Discipline-Adaptive Pass 2 & Pass 3 Checklists

Select the checklist matching the paper's discipline classified in Pass 1. Always attach evidence labels (`来源:`, `图表证据:`, `推断:`, `建议:`).

### A. 实验 / 材料 / 化学 / 生物 / 器件与传热流体类 (Experimental / Devices / Materials / Chem / Bio)

- **Pass 2 (结构机理、工艺链与图表证据)**:
  1. **结构/材料设计原理**：每一层几何、孔隙/流道拓扑、界面或材料组分各自承担什么物理/化学功能？流体/载流子/反应物路径如何逐级演进？
  2. **加工、封装与测试链路**：晶圆/样品制备步骤、键合/组装方式、传感器排布与标定方法、核心计算式（如热阻分解、热损校正、效率/COP 定义）及不确定度传递链路。
  3. **图表规范性与逐图解读**：坐标轴名称与单位、拟合曲线函数形式、误差棒来源（区分单样品重复测量误差 vs 多样品批次 SD）、统计显著性。
  4. **对照与权衡**：各对照组（如不同几何宽度、有无微结构、基准材料）之间哪些指标变好、哪些变差？是否存在反直觉的尺度反转现象？
  5. **待补引文**：支撑物理机理、前期原型演化或关键工艺/测试方法的前置参考文献。
- **Pass 3 (虚拟复现与假设批判)**:
  1. **实验可复现性推演**：按正文与 Methods 从头走一遍制备/封装/测试流程，找出被外置到 SI 或缺失的关键尺寸、退火/键合窗口、密封方式与物性取值假设。
  2. **隐含假设质疑**：是否存在均匀加载 vs 局部热点差异、单样品 vs 批次稳定性缺失、长期堵塞/腐蚀/热循环疲劳未测、选区代表性偏差或替代解释？
  3. **机理与数据一致性**：定量曲线与提出的物理/仿真模型是否完全自洽？

### B. 计算 / 算法 / AI / 工程仿真类 (Computational / Algorithm / AI / Simulation)

- **Pass 2 (架构机理、基线与消融)**:
  1. **问题形式化与模块设计原理**：输入/输出定义、目标函数、网络/求解器每个子模块的设计动机及数据流向。
  2. **训练/求解链路与超参**：离散格式/优化器、损失项权重、训练/收敛条件、关键超参及算力规模。
  3. **逐图解读与消融分析**：每张曲线/消融/可视化图说明什么？消融实验是否逐项隔离了每个模块？
  4. **基线公平性与开销权衡**：对比方法是否在同一数据集、算力/网格精度/调参预算下测试？精度与时延/显存/复杂度如何权衡？
  5. **待补引文**：核心 Backbone、损失函数、Benchmark 数据集或物理求解器来源文献。
- **Pass 3 (虚拟复现与假设批判)**:
  1. **算法/仿真虚拟复现**：逐行梳理伪代码或数值离散流程，定位未说明的超参、初始化、边界条件特判或数据泄漏风险。
  2. **极端边界失效分析**：在分布外数据、高噪声、病态条件或强非线性下，核心假设是否失效？
  3. **可迁移性评估**：哪些模块可直接复用到用户当前课题？需要修改哪些前提假设？

### C. 理论 / 方法学类 (Theoretical / Mathematical / Analytical)

- **Pass 2 (主线逻辑与定理依赖)**:
  1. **跳过繁琐证明**：先梳理公理/前提假设 $\rightarrow$ 核心引理 $\rightarrow$ 主定理的逻辑依赖图与物理/几何直觉。
  2. **符号与量纲**：全篇符号定义是否一致？物理/数学量纲是否自洽？
  3. **直觉与特例**：定理在退化条件（如维度 $d=1$、线性近似、零噪声）下是否与已知经典结论一致？
- **Pass 3 (逐条推导与假设批判)**:
  1. **虚拟重证**：基于相同前提假设尝试自行推导关键定理/不等式，定位作者跳步或依赖隐含正则性条件之处。
  2. **紧致性与反例**：界限（Bounds）是否紧致？能否构造反例推翻过强推论？

### D. 综述类 (Survey / Review)

- **Pass 2 (覆盖度与分类体系)**:
  1. **检索与时间窗口**：综述涵盖的年份范围、数据库与纳入/排除标准是否明确？
  2. **分类法正交性**：作者提出的 Taxonomy（分类维度）是否互斥且完备？每类代表方案的核心机制差异是什么？
  3. **横向对比质量**：是否提供了定量/定性对比表，而非简单罗列文献摘要？
- **Pass 3 (视角批判与机会识别)**:
  1. **视角盲区**：是否遗漏关键学派、跨学科分支或最新突破？
  2. **开放问题落地性**：综述末尾提出的 Open Challenges 中，哪些是真正可检验的研究切入点？

---

## 4. Pass 3 Virtual Re-Implementation Output Template

```markdown
### 虚拟复现与流程对照（Virtual Re-Implementation）
1. **假定前提**：[列出复现必须成立的前提条件]
2. **步骤重构**：[按顺序写出复现核心步骤 / 关键公式链]
3. **缺口与隐含细节（正文未明说）**：
   - 缺口 1：[例如：未说明退火温度 / 未给出随机种子与边界条件]（来源: Methods, p. X）
4. **假设质疑与批判（Critique）**：
   - 质疑 1：[针对具体论断或实验设计的质疑]（推断: ...）
5. **局限性对照**：
   - 作者自述局限：[来源: Discussion, p. X]
   - 审稿视角补充局限：[推断: ...]
6. **对本课题的启发与改进方案（Future Work）**：
   - [建议: 可迁移思路 / 规避坑点 / 拟验证对照实验]
```
