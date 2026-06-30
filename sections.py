"""
sections.py
-----------
One render_* function per dashboard section. app.py simply calls these
in order. Splitting things up this way means a judge-feedback tweak to
one section (say, "add a 5th generalization sample") only touches one
function here.

Every section now:
  - renders inside a bordered "card" (theme.card) so it reads as a
    distinct block instead of floating on bare background
  - briefly shows a skeleton shimmer placeholder before swapping in
    its real content, via theme.skeleton_*() + st.empty()

Flow (per the hackathon narrative redesign):
    Header
    Top Metrics
    Generalization Results   <- proves the model isn't overfit to one image
    Performance Summary
    Selected Sample Analysis <- 2 representative scenes, each stacked as
                                 input / heatmap / healed graph
    Stress Test Summary
    Top Critical Nodes
    Footer
"""

import time

import streamlit as st

from data_loader import (
    load_generalization_samples,
    load_selected_samples,
    get_performance_summary,
    get_stress_test_summary,
    get_top_critical_nodes,
    get_top_metrics,
)
from theme import (
    card,
    skeleton_text_block,
    skeleton_image,
    skeleton_rows,
    framed_image,
    render_chip_html_table,
    render_team_strip,
)

# Tiny artificial delay so the skeleton is actually visible for fast local
# data instead of flashing for one frame. Real model-inference / large-file
# loads will naturally take longer than this on their own.
_MIN_LOAD_SECONDS = 0.35


# ----------------------------------------------------------------
# Header
# ----------------------------------------------------------------

def render_header():
    st.title("RouteResilience")
    st.markdown('<div class="rr-accent-bar"></div>', unsafe_allow_html=True)
    st.subheader("Occlusion-Robust Road Extraction & Graph-Theoretic Criticality Analysis")
    st.caption("Bharatiya Antariksh Hackathon 2026 | ISRO x Hack2Skill")

    render_team_strip(
        team_name="Team NullPointer!",
        members=[
            {"name": "Pritam Thopate", "role": "Lead"},
            {"name": "Omkar Jadhav"},
            {"name": "Sourish Paul"},
            {"name": "Nikhil Kindre"},
        ],
        meta="Terna Engineering College, Navi Mumbai",
    )

    st.divider()


# ----------------------------------------------------------------
# Top metrics
# ----------------------------------------------------------------

def render_top_metrics():
    placeholder = st.empty()
    with placeholder.container():
        cols = st.columns(5)
        for c in cols:
            with c:
                skeleton_rows(n=2)
    time.sleep(_MIN_LOAD_SECONDS)

    metrics = get_top_metrics()
    with placeholder.container():
        cols = st.columns(5)
        cols[0].metric("Resilience Score", metrics["Resilience Score"])
        cols[1].metric("Nodes", metrics["Nodes"])
        cols[2].metric("Edges", metrics["Edges"])
        cols[3].metric("Components", metrics["Components"])
        cols[4].metric("Healing Efficiency", metrics["Healing Efficiency"])

    st.divider()


# ----------------------------------------------------------------
# Generalization results
# ----------------------------------------------------------------

def render_generalization_results():
    placeholder = st.empty()

    # Peek at how many samples exist so the skeleton shows the right number
    # of placeholders instead of a hardcoded guess.
    samples = load_generalization_samples()
    skeleton_count = max(len(samples), 1)

    with placeholder.container():
        with card("Generalization Results", "Model performance on multiple unseen satellite scenes"):
            for _ in range(skeleton_count):
                skeleton_image(height=320)

    time.sleep(_MIN_LOAD_SECONDS)

    with placeholder.container():
        with card("Generalization Results", "Model performance on multiple unseen satellite scenes"):
            if not samples:
                st.info(
                    "No generalization samples found. Add combined input/prediction "
                    "images to `assets/generalization/` named `gen_1.png`, `gen_2.png`, "
                    "etc. — each file should already show the input tile and predicted "
                    "road mask side by side."
                )
            else:
                # Each sample image already contains both the input tile and the
                # predicted mask side-by-side (e.g. a saved matplotlib figure), so
                # it renders as a single full-width framed image rather than a
                # two-column input/prediction split.
                for sample in samples:
                    framed_image(sample["path"], caption=sample["label"], height=320)

    st.divider()


# ----------------------------------------------------------------
# Performance summary
# ----------------------------------------------------------------

def render_performance_summary():
    placeholder = st.empty()

    with placeholder.container():
        with card("Performance Summary"):
            skeleton_rows(n=6)

    time.sleep(_MIN_LOAD_SECONDS)
    summary = get_performance_summary()

    with placeholder.container():
        with card("Performance Summary"):
            st.table(summary)

    st.divider()


# ----------------------------------------------------------------
# Selected sample analysis
# ----------------------------------------------------------------

def render_selected_sample():
    placeholder = st.empty()

    # Peek at how many sample trios exist so the skeleton shows the right
    # number of placeholder rows instead of a hardcoded guess of 1.
    samples = load_selected_samples()
    skeleton_count = max(len(samples), 1)

    with placeholder.container():
        with card(
            "Selected Sample Analysis",
            "Detailed graph-theoretic breakdown on representative scenes",
        ):
            for i in range(skeleton_count):
                cols = st.columns(3)
                for c in cols:
                    with c:
                        skeleton_image(height=280)
                if i < skeleton_count - 1:
                    st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

    time.sleep(_MIN_LOAD_SECONDS)

    with placeholder.container():
        with card(
            "Selected Sample Analysis",
            "Detailed graph-theoretic breakdown on representative scenes",
        ):
            if not samples:
                st.info(
                    "No selected-sample trios found. Add `sample_1_input.png`, "
                    "`sample_1_heatmap.png`, and `sample_1_graph.png` (and "
                    "`sample_2_*`, etc.) to `assets/analysis/` — a sample only "
                    "appears once all three of its files are present."
                )
            else:
                # Each sample gets its own full row: input, heatmap, and
                # healed graph side by side — then the next sample's row
                # stacks below it, rather than only ever showing one scene.
                for i, sample in enumerate(samples):
                    st.markdown(f"**{sample['label']}**")
                    cols = st.columns(3)
                    with cols[0]:
                        framed_image(
                            sample["input"], caption="Input Satellite Image", height=280
                        )
                    with cols[1]:
                        framed_image(
                            sample["heatmap"], caption="Road Criticality Heatmap", height=280
                        )
                    with cols[2]:
                        framed_image(
                            sample["graph"], caption="Healed Road Network", height=280
                        )
                    if i < len(samples) - 1:
                        st.markdown("<div style='height: 4px;'></div>", unsafe_allow_html=True)

    st.divider()


# ----------------------------------------------------------------
# Stress test summary
# ----------------------------------------------------------------

def render_stress_test():
    placeholder = st.empty()

    with placeholder.container():
        with card("Stress Test Summary"):
            skeleton_rows(n=4)

    time.sleep(_MIN_LOAD_SECONDS)
    stress = get_stress_test_summary()

    with placeholder.container():
        with card("Stress Test Summary"):
            render_chip_html_table(stress, chip_columns=["Status"])

    st.divider()


# ----------------------------------------------------------------
# Top critical nodes
# ----------------------------------------------------------------

def render_critical_nodes(centrality: dict):
    placeholder = st.empty()

    with placeholder.container():
        with card("Top 10 Critical Nodes"):
            skeleton_rows(n=10)

    time.sleep(_MIN_LOAD_SECONDS)
    critical_df = get_top_critical_nodes(centrality, top_n=10)

    with placeholder.container():
        with card("Top 10 Critical Nodes"):
            render_chip_html_table(critical_df, chip_columns=["Risk Level"])

    st.divider()


# ----------------------------------------------------------------
# Footer
# ----------------------------------------------------------------

def render_footer():
    st.markdown(
        """
        <div class="rr-footer">
            RouteResilience | Built using U-Net, Morphological Healing,
            Graph Theory, NetworkX and Betweenness Centrality
            <br>
            Bharatiya Antariksh Hackathon 2026
        </div>
        """,
        unsafe_allow_html=True,
    )