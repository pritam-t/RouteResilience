import streamlit as st
import networkx as nx
import json
import pandas as pd
from PIL import Image

# ==========================================================
# PAGE CONFIG
# ==========================================================

st.set_page_config(
    page_title="RouteResilience",
    page_icon="🗺️",
    layout="wide"
)

# ==========================================================
# CUSTOM CSS
# ==========================================================

st.markdown("""
<style>

.main{
    background:#0d1117;
}

div[data-testid="metric-container"]{
    background:#161b22;
    border:1px solid #30363d;
    padding:18px;
    border-radius:12px;
}

thead tr th{
    background:#161b22 !important;
}

</style>
""", unsafe_allow_html=True)

# ==========================================================
# LOAD GRAPH
# ==========================================================

G = nx.read_graphml("graph/healed_graph.graphml")

if G.is_directed():
    G = G.to_undirected()

# load centrality
with open("graph/centrality.json","r") as f:
    centrality_raw = json.load(f)

centrality = {
    k: float(v)
    for k,v in centrality_raw.items()
}

# ==========================================================
# HEADER
# ==========================================================

st.title("🗺️ RouteResilience")

st.subheader(
    "Occlusion-Robust Road Extraction & Graph-Theoretic Criticality Analysis"
)

st.caption(
    "Bharatiya Antariksh Hackathon 2026 | ISRO × Hack2Skill"
)

st.divider()

# ==========================================================
# METRICS
# ==========================================================

c1,c2,c3,c4,c5 = st.columns(5)

c1.metric(
    "🏆 Resilience Score",
    "89.86"
)

c2.metric(
    "🔵 Nodes",
    "589"
)

c3.metric(
    "🔗 Edges",
    "610"
)

c4.metric(
    "🧩 Components",
    "3"
)

c5.metric(
    "🩹 Healing Efficiency",
    "95%"
)

st.divider()

# ==========================================================
# IMAGES
# ==========================================================

left,right = st.columns(2)

with left:

    st.subheader("📡 Input Satellite Image")

    st.image(
        "assets/sample_input.jpg",
        use_container_width=True
    )

with right:

    st.subheader("🔥 Road Criticality Heatmap")

    st.image(
        "assets/criticality_heatmap.png",
        use_container_width=True
    )

st.divider()

# ==========================================================
# PERFORMANCE SUMMARY
# ==========================================================

st.subheader("📊 Performance Summary")

summary = pd.DataFrame({

    "Metric":[
        "IoU Score",
        "Initial Components",
        "Final Components",
        "Largest Component Ratio",
        "Healing Efficiency",
        "Resilience Score"
    ],

    "Value":[
        "0.6182",
        "20",
        "1",
        "0.878",
        "95%",
        "89.86"
    ]

})

st.table(summary)

st.divider()

# ==========================================================
# HEALED GRAPH
# ==========================================================

st.subheader("🛣️ Final Healed Road Network")

st.image(
    "assets/final_graph.png",
    use_container_width=True
)

st.divider()

# ==========================================================
# STRESS TEST
# ==========================================================

st.subheader("⚡ Stress Test Summary")

stress = pd.DataFrame({

    "Scenario":[
        "Normal Network",
        "Remove Top 1 Node",
        "Remove Top 5 Nodes",
        "Remove Top 10 Nodes"
    ],

    "Largest Component Ratio":[
        "87.8%",
        "73.0%",
        "65.2%",
        "36.1%"
    ],

    "Status":[
        "🟢 Healthy",
        "🟡 Degraded",
        "🟠 Stressed",
        "🔴 Critical"
    ]

})

st.dataframe(
    stress,
    use_container_width=True,
    hide_index=True
)

st.divider()

# ==========================================================
# TOP CRITICAL NODES
# ==========================================================

st.subheader("🏆 Top 10 Critical Nodes")

top_nodes = sorted(
    centrality.items(),
    key=lambda x:x[1],
    reverse=True
)[:10]

critical_df = pd.DataFrame(
    top_nodes,
    columns=[
        "Node",
        "Criticality Score"
    ]
)

critical_df["Criticality Score"] = critical_df[
    "Criticality Score"
].round(4)

def risk(score):

    if score >= 0.30:
        return "🔴 Critical"

    elif score >= 0.10:
        return "🟡 Moderate"

    return "🟢 Low"

critical_df["Risk Level"] = critical_df[
    "Criticality Score"
].apply(risk)

st.dataframe(
    critical_df,
    use_container_width=True,
    hide_index=True
)

st.divider()

# ==========================================================
# FOOTER
# ==========================================================

st.caption(
    "RouteResilience | Built using U-Net, Morphological Healing, Graph Theory, NetworkX and Betweenness Centrality"
)