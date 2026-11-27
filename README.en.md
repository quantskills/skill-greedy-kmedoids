# Greedy K-Medoids Factor Selection

[Simplified Chinese](README.md) | English

`skill-greedy-kmedoids` is an independent QuantSkills Community Project. Select real factor medoids with deterministic greedy K-Medoids on train-only distances.

## Scope

- Use when an agent needs interpretable representatives that minimize within-cluster dissimilarity.
- Do not emit synthetic centroids or use validation and OOS performance to initialize medoids.
- Valid and OOS or holdout data must follow the freeze and leakage rules in `SKILL.md`.

## Method

Greedy K-Medoids selects actual factors as centers directly from the Train-period distance matrix, making representatives interpretable. The implementation uses deterministic BUILD initialization without a later swap phase:

1. Choose the factor with minimum total distance to all factors as the first medoid.
2. Repeatedly add the unselected factor that maximally reduces total nearest-medoid distance.
3. Assign every factor to its nearest medoid.
4. Resolve distance or gain ties deterministically from sorted factor IDs, and force each medoid to own itself.

Distance is the clipped `[0, 2]` correlation distance averaged across Train daily IC and layer-spread series. The medoids themselves are the selected representatives; the `0.80 × robust quality + 0.20 × centrality` score remains diagnostic and does not replace them.

## Train-only preprocessing

- Input requires `date`, `factor`, `ic`, and `layer_spread`, with optional `layer_N` columns.
- Negative factors are reoriented from Train mean IC, with layer order reversed when present.
- Incomplete curves are rejected unless `--impute-missing` enables Train-median imputation.
- Factor IDs are sorted before deterministic `argmin/argmax` tie-breaking.
- Valid and OOS never affect distance, medoid initialization, assignments, or K.

## Key parameters

| Parameter | Meaning |
|---|---|
| `--n-clusters` | Number of medoids and clusters; may be repeated |
| `--manifest` | Optional frozen factor universe |
| `--impute-missing` | Explicit Train-median imputation |
| `--random-state` | Common audit field; deterministic BUILD itself does not sample randomly |

## Main outputs

| File | Contents |
|---|---|
| `ranked_factor_set.json` | Standard representative set containing the medoids |
| `cluster_assignments.csv` | Factor-to-medoid assignments and diagnostic scores |
| `medoid_indices.npy` | Medoid indices in frozen factor order |
| `train_distance.npy` | Train-only correlation-distance matrix |
| `method_metadata.json` | BUILD rule, tie-breaking, objective, and representative rule |
| `audit_receipt.json` | Parameters, time boundaries, and input/output SHA256 |

## Uses and limitations

- Useful when representatives must be real factors, interpretable, and deterministic.
- Requires a predeclared K; this implementation does not select cluster count.
- BUILD is greedy and has no swap refinement, so it does not guarantee the global K-Medoids optimum.
- The distance matrix requires `O(N^2)` memory.
- Train-period correlation similarity does not imply shared economic mechanism or future efficacy.

## Research disclosure

- Data source: use only public data, user-provided local data, or material the user has the right to use, and record provenance.
- Assumptions: state time semantics, universe construction, factor direction, missing-value handling, and label availability.
- Parameters: persist thresholds, seeds, split boundaries, preprocessing, and method settings.
- Limitations: disclose sample dependence, instability, approximations, missingness, and untested regimes.
- Risk boundary: all artifacts are for quantitative research and education only.

## Current status

- Catalog: `02.factor-selection`
- Workflow: `factor-screening`
- Validation: `runnable`
- License: `GPL-3.0-only`

The repository contains an execution-tested Python CLI, independent dependencies, a synthetic fixture generator, and pytest smoke tests.

## Runnable implementation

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

The primary structured output is `ranked_factor_set.json` using the `ranked-factor-set` 1.0.0 profile. Additional artifacts provide method-specific audit evidence.

## Entrypoints

- `SKILL.md`: canonical Skill instructions and QuantSkills frontmatter.
- `references/protocol.md`: temporal boundary, input audit, and output acceptance contract.
- `references/source_boundary.md`: data, licensing, privacy, and research-risk boundary.

## Disclaimer

This project is for quantitative research and education only. It is not investment advice, a return guarantee, or production approval.
