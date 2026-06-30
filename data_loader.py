"""
data_loader.py
--------------
All data-loading logic for the RouteResilience dashboard:
  - graph + centrality loading
  - generalization sample discovery (assets/generalization/*)
  - static performance summary / stress test tables

Keeping this separate from app.py / sections.py means that if the
underlying graph file, centrality file, or asset folder structure
changes, only this file needs to be touched.
"""

import json
import os
import glob

import networkx as nx
import pandas as pd

# ----------------------------------------------------------------
# Paths (change these if your folder layout differs)
# ----------------------------------------------------------------
#
# IMPORTANT: these are built from this file's own location on disk
# (BASE_DIR), not from the current working directory. Relative paths
# like "assets/generalization" only work if Streamlit happens to be
# launched from exactly the project folder — if it's launched from
# anywhere else (a different terminal cwd, a different "Run" config
# in an IDE, etc.) those relative paths silently resolve to the wrong
# place and glob just finds nothing, with no error. Anchoring to
# BASE_DIR makes asset discovery work no matter where `streamlit run`
# is invoked from.

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

GRAPH_PATH = os.path.join(BASE_DIR, "graph", "healed_graph.graphml")
CENTRALITY_PATH = os.path.join(BASE_DIR, "graph", "centrality.json")

GENERALIZATION_DIR = os.path.join(BASE_DIR, "assets", "generalization")
ANALYSIS_DIR = os.path.join(BASE_DIR, "assets", "analysis")


# ----------------------------------------------------------------
# Graph + centrality
# ----------------------------------------------------------------

def load_graph(path: str = GRAPH_PATH) -> nx.Graph:
    """Load the healed road graph and force it to undirected."""
    graph = nx.read_graphml(path)
    if graph.is_directed():
        graph = graph.to_undirected()
    return graph


def load_centrality(path: str = CENTRALITY_PATH) -> dict:
    """Load node betweenness-centrality scores from JSON."""
    with open(path, "r") as f:
        raw = json.load(f)
    return {k: float(v) for k, v in raw.items()}


def get_top_critical_nodes(centrality: dict, top_n: int = 10) -> pd.DataFrame:
    """Return a DataFrame of the top-N most critical nodes with risk labels."""
    top_nodes = sorted(centrality.items(), key=lambda x: x[1], reverse=True)[:top_n]

    df = pd.DataFrame(top_nodes, columns=["Node", "Criticality Score"])
    df["Criticality Score"] = df["Criticality Score"].round(4)

    def risk(score):
        if score >= 0.30:
            return "Critical"
        elif score >= 0.10:
            return "Moderate"
        return "Low"

    df["Risk Level"] = df["Criticality Score"].apply(risk)
    return df


# ----------------------------------------------------------------
# Generalization samples (the new "multiple unseen scenes" section)
# ----------------------------------------------------------------

def load_generalization_samples(directory: str = GENERALIZATION_DIR) -> list[dict]:
    """
    Discover generalization sample images inside assets/generalization/.

    Each sample is a SINGLE image that already contains both the input
    satellite tile and the predicted road mask side-by-side (e.g. a
    matplotlib figure saved with two subplots and titles baked in) —
    not separate input/pred files.

    Matches filenames like:
        gen_1.png, gen_2.png, gen_3.png, ...
        gen1.png, sample_1.png, sample1.jpg, ...
    Any image extension (.jpg, .jpeg, .png) is supported.

    Returns a list of dicts, sorted by the numeric index in the filename:
        [{"label": "Sample 3", "path": "assets/generalization/gen_3.png"}, ...]
    """
    candidates = []
    for ext in ("*.jpg", "*.jpeg", "*.png"):
        candidates.extend(glob.glob(os.path.join(directory, ext)))

    def extract_index(filepath):
        base = os.path.basename(filepath)
        name, _ = os.path.splitext(base)
        digits = "".join(ch for ch in name if ch.isdigit())
        return int(digits) if digits else None

    indexed = []
    for f in candidates:
        idx = extract_index(f)
        if idx is not None:
            indexed.append((idx, f))

    indexed.sort(key=lambda pair: pair[0])

    return [
        {"label": f"Sample {idx}", "path": path}
        for idx, path in indexed
    ]


# Backwards-compatible alias in case anything else still imports the old name.
load_generalization_pairs = load_generalization_samples


# ----------------------------------------------------------------
# Selected sample analysis (multiple representative scenes, each with
# its own input / heatmap / healed-graph trio)
# ----------------------------------------------------------------

def load_selected_samples(directory: str = ANALYSIS_DIR) -> list[dict]:
    """
    Discover "Selected Sample Analysis" image trios inside assets/analysis/.

    Unlike the generalization section (one combined image per sample),
    each sample here is THREE separate files sharing a common index:
        sample_1_input.png
        sample_1_heatmap.png
        sample_1_graph.png
        sample_2_input.png
        sample_2_heatmap.png
        sample_2_graph.png
        ...
    Any image extension (.jpg, .jpeg, .png) is supported, and the sample
    count is not hardcoded — add a sample_3_* trio and it just shows up.

    A sample is only included once all three of its files are present,
    so a partially-uploaded trio doesn't render a broken row mid-demo.

    Returns a list of dicts sorted by sample index:
        [
            {
                "label": "Sample 1",
                "input": ".../sample_1_input.png",
                "heatmap": ".../sample_1_heatmap.png",
                "graph": ".../sample_1_graph.png",
            },
            ...
        ]
    """
    candidates = []
    for ext in ("*.jpg", "*.jpeg", "*.png"):
        candidates.extend(glob.glob(os.path.join(directory, ext)))

    # Group by sample index, keyed by which role (input/heatmap/graph)
    # each filename declares itself as.
    by_index = {}
    for f in candidates:
        base = os.path.basename(f)
        name, _ = os.path.splitext(base)
        parts = name.lower().split("_")

        # Expect names like "sample_1_input" -> ["sample", "1", "input"]
        if len(parts) < 3 or parts[0] != "sample":
            continue

        idx_str, role = parts[1], parts[2]
        if not idx_str.isdigit() or role not in ("input", "heatmap", "graph"):
            continue

        idx = int(idx_str)
        by_index.setdefault(idx, {})[role] = f

    samples = []
    for idx in sorted(by_index):
        trio = by_index[idx]
        if {"input", "heatmap", "graph"}.issubset(trio):
            samples.append({
                "label": f"Sample {idx}",
                "input": trio["input"],
                "heatmap": trio["heatmap"],
                "graph": trio["graph"],
            })

    return samples


# ----------------------------------------------------------------
# Static summary tables
# ----------------------------------------------------------------

def get_performance_summary() -> pd.DataFrame:
    return pd.DataFrame({
        "Metric": [
            "IoU Score",
            "Initial Components",
            "Final Components",
            "Largest Component Ratio",
            "Healing Efficiency",
            "Resilience Score",
        ],
        "Value": [
            "0.6182",
            "20",
            "1",
            "0.878",
            "95%",
            "89.86",
        ],
    })


def get_stress_test_summary() -> pd.DataFrame:
    return pd.DataFrame({
        "Scenario": [
            "Normal Network",
            "Remove Top 1 Node",
            "Remove Top 5 Nodes",
            "Remove Top 10 Nodes",
        ],
        "Largest Component Ratio": [
            "87.8%",
            "73.0%",
            "65.2%",
            "36.1%",
        ],
        "Status": [
            "Healthy",
            "Degraded",
            "Stressed",
            "Critical",
        ],
    })


def get_top_metrics() -> dict:
    """Static headline metrics shown at the top of the dashboard."""
    return {
        "Resilience Score": "89.86",
        "Nodes": "589",
        "Edges": "610",
        "Components": "3",
        "Healing Efficiency": "95%",
    }