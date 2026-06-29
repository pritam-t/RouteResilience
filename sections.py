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
    Selected Sample Analysis <- input + criticality heatmap, one representative scene
    Final Healed Road Graph  <- fixed-height framed image, no longer stretches the page
    Stress Test Summary
    Top Critical Nodes
    Footer
"""

import time

import streamlit as st

from data_loader import (
    load_generalization_samples,
    get_performance_summary,
    get_stress_test_summary,
    get_top_critical_nodes,
    get_top_metrics,
    SAMPLE_INPUT_PATH,
    HEATMAP_PATH,
    FINAL_GRAPH_PATH,
)
from theme import (
    card,
    skeleton_text_block,
    skeleton_image,
    skeleton_rows,
    framed_image,
    render_chip_html_table,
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

    with placeholder.container():
        with card("Selected Sample Analysis", "Detailed graph-theoretic breakdown on one representative scene"):
            cols = st.columns(2)
            with cols[0]:
                skeleton_image()
            with cols[1]:
                skeleton_image()

    time.sleep(_MIN_LOAD_SECONDS)

    with placeholder.container():
        with card("Selected Sample Analysis", "Detailed graph-theoretic breakdown on one representative scene"):
            cols = st.columns(2)
            with cols[0]:
                framed_image(SAMPLE_INPUT_PATH, caption="Input Satellite Image")
            with cols[1]:
                framed_image(HEATMAP_PATH, caption="Road Criticality Heatmap")

    st.divider()


# ----------------------------------------------------------------
# Final healed road graph
# ----------------------------------------------------------------

def render_final_graph():
    placeholder = st.empty()

    with placeholder.container():
        with card("Final Healed Road Network"):
            skeleton_image()

    time.sleep(_MIN_LOAD_SECONDS)

    with placeholder.container():
        with card("Final Healed Road Network"):
            # fit="full": this is the one section meant to fill the card
            # edge-to-edge as a hero visual — unlike the generalization
            # samples and selected-sample images, which now hug their own
            # aspect ratio (fit="auto") instead of stretching with big
            # empty margins.
            framed_image(FINAL_GRAPH_PATH, fit="full")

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
            Team NullPointer! &middot; Terna Engineering College &middot;
            Pritam Thopate (Lead), Omkar Jadhav, Sourish Paul, Nikhil Kindre
            <br>
            Bharatiya Antariksh Hackathon 2026
        </div>
        """,
        unsafe_allow_html=True,
    )