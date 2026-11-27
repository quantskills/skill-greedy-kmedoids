# Greedy K-Medoids Factor Selection

简体中文 | [English](README.en.md)

`skill-greedy-kmedoids` 是一个独立的 QuantSkills Community Project，用于执行 `Greedy K-Medoids Factor Selection` 方法，并按冻结的时间边界输出可审计的研究结果。

## 适用边界

- 适用于：使用本仓库声明的 `Greedy K-Medoids Factor Selection` 方法处理本地因子面板。
- 方法专属的排除条件和失败规则见 `SKILL.md`。
- Valid 和 OOS/holdout 不得违反 `SKILL.md` 中的冻结与防泄漏规则。

## 方法原理

Greedy K-Medoids 在因子之间的训练期相关距离上直接选择真实因子作为中心点，因此代表结果具有明确可解释性。本实现采用确定性的 BUILD 初始化，不执行后续 swap 优化：

1. 选择到所有因子距离总和最小的因子作为第一个 medoid。
2. 每轮选择能最大程度降低当前总最近距离的未选因子。
3. 将每个因子分配给距离最近的 medoid。
4. 距离或收益并列时按已排序的因子 ID 确定性处理，并保证每个 medoid 归属于自己的簇。

相关距离由训练期每日 IC 与 layer spread 的相关性均值构造，范围截断到 `[0, 2]`。选出的 medoid 就是最终代表因子；`0.80 × 稳健质量 + 0.20 × 中心性` 仅作为诊断分数，不替换 medoid。

## 训练期预处理

- 输入至少包含 `date`、`factor`、`ic`、`layer_spread`，可附加 `layer_N` 列。
- 负向因子根据 Train 平均 IC 统一方向，分层列同步反序。
- 默认拒绝缺失曲线；`--impute-missing` 才启用 Train 中位数填补。
- 候选因子按 ID 排序，配合确定性 `argmin/argmax` 形成稳定 tie-break。
- Valid 和 OOS 不参与距离、medoid 初始化、分配或簇数选择。

## 关键参数

| 参数 | 含义 |
|---|---|
| `--n-clusters` | medoid 数量和最终簇数，可重复传入 |
| `--manifest` | 可选冻结因子清单 |
| `--impute-missing` | 是否允许训练期中位数填补 |
| `--random-state` | 统一审计字段；当前确定性 BUILD 本身不依赖随机抽样 |

## 主要输出

| 文件 | 内容 |
|---|---|
| `ranked_factor_set.json` | medoid 组成的标准代表因子集 |
| `cluster_assignments.csv` | 因子到 medoid 簇的分配和诊断分数 |
| `medoid_indices.npy` | medoid 在冻结因子顺序中的索引 |
| `train_distance.npy` | Train-only 相关距离矩阵 |
| `method_metadata.json` | BUILD 算法、tie-break、目标函数和代表规则 |
| `audit_receipt.json` | 参数、时间边界和输入输出 SHA256 |

## 适用场景与限制

- 适合必须保留真实因子、强调可解释代表和确定性复现的去冗余任务。
- 需要预先给定 K，当前实现不自动选择簇数。
- BUILD 是贪心初始化且没有 swap 精修，不保证获得全局最优 K-Medoids 解。
- 距离矩阵占用 `O(N^2)` 内存，大因子池需评估资源。
- 相关距离只能反映训练期曲线相似性，不代表经济机制相同或未来有效。

## 研究披露

- 数据来源：仅使用公开数据、用户提供的本地数据或用户有权使用的材料，并记录数据血缘。
- 假设：明确时间语义、股票池、因子方向、缺失值和标签可用性。
- 参数：保存阈值、随机种子、时间切分、预处理和方法设置。
- 限制：披露样本依赖、不稳定性、近似计算、数据缺失和未覆盖的市场环境。
- 风险边界：所有产物仅用于量化研究与教育。

## 当前状态

- Catalog: `02.factor-selection`
- Workflow: `factor-screening`
- Validation: `runnable`
- License: `GPL-3.0-only`

当前仓库包含经过 smoke 测试的 Python CLI、独立依赖、合成示例和 pytest 测试。

## 可运行实现

```bash
python -m pip install -r requirements.txt
python scripts/run_greedy_kmedoids.py \
  --curves /path/to/train_curves.csv \
  --n-clusters 20 \
  --output-dir /path/to/output \
  --train-start 2020-01-01 \
  --train-end 2023-12-31
python -m pytest -q
```

核心结构化输出为 `ranked_factor_set.json`，其 Profile 为 `ranked-factor-set` 1.0.0；其余文件用于方法审计与复现。

## 入口

- `SKILL.md`：权威 Skill 指令和 QuantSkills frontmatter。
- `references/protocol.md`：时间边界、输入审计和输出验收。
- `references/source_boundary.md`：数据、许可证、隐私和研究风险边界。

## 声明

本项目仅用于量化研究与教育，不构成投资建议、收益保证或生产上线批准。
