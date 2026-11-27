from __future__ import annotations

import json
import sys

import numpy as np
from pathlib import Path
import subprocess
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "run_greedy_kmedoids.py"
sys.path.insert(0, str(ROOT / "scripts"))
from hierarchical_methods import greedy_build


def prepare(tmp_path: Path) -> Path:
    curves = tmp_path / "curves.csv"
    subprocess.run(
        [sys.executable, str(ROOT / "examples/generate_smoke_curves.py"), "--output-file", str(curves)],
        check=True,
        text=True,
        capture_output=True,
    )
    return curves


def run_cli(tmp_path: Path, output_name: str) -> Path:
    curves = prepare(tmp_path)
    output = tmp_path / output_name
    command = [
        sys.executable,
        str(SCRIPT),
        "--curves",
        str(curves),
        "--output-dir",
        str(output),
        "--train-start",
        "2022-12-20",
        "--train-end",
        "2023-01-12",
        "--n-clusters",
        "3",
        "--random-state",
        "7",
    ]
    result = subprocess.run(command, text=True, capture_output=True)
    assert result.returncode == 0, result.stderr
    return output


def test_smoke_is_deterministic_and_emits_ranked_envelope(tmp_path: Path) -> None:
    first = run_cli(tmp_path / "first", "out")
    second = run_cli(tmp_path / "second", "out")
    first_output = first / "."
    second_output = second / "."
    envelope_a = json.loads((first_output / "ranked_factor_set.json").read_text(encoding="utf-8"))
    envelope_b = json.loads((second_output / "ranked_factor_set.json").read_text(encoding="utf-8"))
    assert envelope_a["$contract"]["profile"] == "ranked-factor-set"
    stable_a = [
        {key: value for key, value in record.items() if key != "lineage"}
        for record in envelope_a["payload"]["records"]
    ]
    stable_b = [
        {key: value for key, value in record.items() if key != "lineage"}
        for record in envelope_b["payload"]["records"]
    ]
    assert stable_a == stable_b
    sha_a = envelope_a["payload"]["records"][0]["lineage"]["sources"][0]["sha256"]
    sha_b = envelope_b["payload"]["records"][0]["lineage"]["sources"][0]["sha256"]
    assert sha_a == sha_b
    assignments_a = pd.read_csv(first_output / "cluster_assignments.csv")
    assignments_b = pd.read_csv(second_output / "cluster_assignments.csv")
    pd.testing.assert_frame_equal(assignments_a, assignments_b)
    assert assignments_a["representative"].sum() == 3

def test_greedy_build_extreme_k_and_ties() -> None:
    distance = np.ones((4, 4), dtype=float)
    np.fill_diagonal(distance, 0.0)

    labels_one, medoids_one = greedy_build(distance, 1)
    assert medoids_one == [0]
    assert np.array_equal(labels_one, np.zeros(4, dtype=int))

    labels_all, medoids_all = greedy_build(distance, 4)
    assert medoids_all == [0, 1, 2, 3]
    assert np.array_equal(labels_all[medoids_all], np.arange(4))

    labels_two, medoids_two = greedy_build(distance, 2)
    assert medoids_two == [0, 1]
    assert len(set(medoids_two)) == 2
    assert np.array_equal(labels_two[medoids_two], np.arange(2))
