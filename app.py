

import streamlit as st

from data_loader import load_graph, load_centrality
from theme import inject_global_css
from sections import (
    render_header,
    render_top_metrics,
    render_generalization_results,
    render_performance_summary,
    render_selected_sample,
    render_final_graph,
    render_stress_test,
    render_critical_nodes,
    render_footer,
)

# ==========================================================
# PAGE CONFIG
# ==========================================================

st.set_page_config(
    page_title="RouteResilience",
    page_icon=":world_map:",
    layout="wide",
)

# ==========================================================
# CUSTOM CSS
# Flat colors only — no gradients anywhere, including the skeleton
# loaders (they use a flat-color opacity pulse, not a gradient sweep).
# Sans-serif (Roboto) typography only — no decorative/funky fonts.
# All theme rules live in theme.py so the look is controlled from one place.
# ==========================================================

inject_global_css()

# ==========================================================
# LOAD DATA
# ==========================================================

graph = load_graph()
centrality = load_centrality()

# ==========================================================
# RENDER DASHBOARD
# ==========================================================

render_header()
render_top_metrics()
render_generalization_results()
render_performance_summary()
render_selected_sample()
render_final_graph()
render_stress_test()
render_critical_nodes(centrality)
render_footer()