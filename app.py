import streamlit as st
import pandas as pd
import plotly.express as px

# -----------------------------
# Page Configuration
# -----------------------------
st.set_page_config(
    page_title="AI Feature Prioritization",
    page_icon="🚀",
    layout="wide"
)

# -----------------------------
# Load Dataset
# -----------------------------
df = pd.read_csv("data.csv")

# -----------------------------
# Header
# -----------------------------
st.title("🚀 AI-Powered Product Feature Prioritization")
st.caption(
    "Customer Need → Business Value → Feature Priority → Product Decision → Roadmap"
)

# -----------------------------
# Sidebar Filters
# -----------------------------
st.sidebar.header("🔍 Filters")

segments = st.sidebar.multiselect(
    "Customer Segment",
    options=sorted(df["Customer Segment"].unique()),
    default=sorted(df["Customer Segment"].unique())
)

sources = st.sidebar.multiselect(
    "Request Source",
    options=sorted(df["Request Source"].unique()),
    default=sorted(df["Request Source"].unique())
)

roadmaps = st.sidebar.multiselect(
    "Roadmap",
    options=["Now", "Next", "Later"],
    default=["Now", "Next", "Later"]
)

filtered_df = df[
    (df["Customer Segment"].isin(segments))
    & (df["Request Source"].isin(sources))
    & (df["Roadmap Quarter"].isin(["Q1", "Q2", "Q3", "Q4"]))
]

filtered_df = filtered_df[
    filtered_df["Roadmap Quarter"].isin(
        df[df["Roadmap Quarter"].isin(["Q1", "Q2", "Q3", "Q4"])]["Roadmap Quarter"]
    )
]

# -----------------------------
# KPI Calculations
# -----------------------------
total_features = len(filtered_df)

high_priority = len(
    filtered_df[filtered_df["Final Priority Score"] >= 4]
)

avg_rice = filtered_df["RICE Score"].mean()

avg_demand = filtered_df["AI Demand Score"].mean()

revenue_opportunity = filtered_df["Revenue Potential"].sum()

# -----------------------------
# KPI Cards
# -----------------------------
col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Total Features", total_features)
col2.metric("High Priority", high_priority)
col3.metric("Avg RICE Score", f"{avg_rice:.2f}")
col4.metric("Customer Demand", f"{avg_demand:.1f}%")
col5.metric("Revenue Opportunity", f"${revenue_opportunity:,.0f}K")

st.divider()

# -----------------------------
# Feature Priority Ranking
# -----------------------------
st.subheader("🏆 Feature Priority Ranking")

top_features = filtered_df.sort_values(
    "Final Priority Score",
    ascending=False
).head(10)

fig_priority = px.bar(
    top_features.sort_values("Final Priority Score"),
    x="Final Priority Score",
    y="Feature Name",
    orientation="h",
    title="Top 10 Features by Final Priority"
)

st.plotly_chart(fig_priority, use_container_width=True)

# -----------------------------
# Impact vs Effort
# -----------------------------
st.subheader("🎯 Impact vs Development Effort")

fig_impact = px.scatter(
    filtered_df,
    x="Development Effort",
    y="Customer Impact Score",
    size="Revenue Potential",
    color="Final Priority Score",
    hover_name="Feature Name",
    title="Impact vs Effort Matrix"
)

st.plotly_chart(fig_impact, use_container_width=True)

# -----------------------------
# RICE Analysis
# -----------------------------
st.subheader("📊 RICE Score Analysis")

rice_df = filtered_df.sort_values(
    "RICE Score",
    ascending=False
).head(10)

fig_rice = px.bar(
    rice_df.sort_values("RICE Score"),
    x="RICE Score",
    y="Feature Name",
    orientation="h",
    title="Top Features by RICE Score"
)

st.plotly_chart(fig_rice, use_container_width=True)

# -----------------------------
# Customer Demand
# -----------------------------
col1, col2 = st.columns(2)

with col1:
    st.subheader("👥 Customer Demand")

    demand_df = (
        filtered_df.groupby("Feature Name")["Number of Customer Requests"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )

    fig_demand = px.bar(
        demand_df,
        x="Number of Customer Requests",
        y="Feature Name",
        orientation="h",
        title="Most Requested Features"
    )

    st.plotly_chart(fig_demand, use_container_width=True)

with col2:
    st.subheader("😊 Customer Sentiment")

    sentiment = filtered_df.copy()

    sentiment["Sentiment"] = sentiment["AI Sentiment Score"].apply(
        lambda x: "Positive" if x > 0.2
        else "Negative" if x < -0.2
        else "Neutral"
    )

    sentiment_count = (
        sentiment["Sentiment"]
        .value_counts()
        .reset_index()
    )

    sentiment_count.columns = ["Sentiment", "Count"]

    fig_sentiment = px.pie(
        sentiment_count,
        names="Sentiment",
        values="Count",
        title="AI-Assisted Customer Sentiment"
    )

    st.plotly_chart(fig_sentiment, use_container_width=True)

# -----------------------------
# Revenue Analysis
# -----------------------------
st.subheader("💰 Revenue Potential")

revenue_df = filtered_df.sort_values(
    "Revenue Potential",
    ascending=False
).head(10)

fig_revenue = px.bar(
    revenue_df,
    x="Feature Name",
    y="Revenue Potential",
    title="Top Revenue Opportunities"
)

st.plotly_chart(fig_revenue, use_container_width=True)

# -----------------------------
# Roadmap
# -----------------------------
st.subheader("🗺️ Product Roadmap")

roadmap_df = filtered_df.copy()

roadmap_df["Roadmap"] = roadmap_df["Final Priority Score"].apply(
    lambda x: "Now" if x >= 4
    else "Next" if x >= 3
    else "Later"
)

roadmap_summary = (
    roadmap_df.groupby("Roadmap")
    .size()
    .reindex(["Now", "Next", "Later"])
    .fillna(0)
    .reset_index(name="Features")
)

fig_roadmap = px.bar(
    roadmap_summary,
    x="Roadmap",
    y="Features",
    title="Now / Next / Later Roadmap"
)

st.plotly_chart(fig_roadmap, use_container_width=True)

# -----------------------------
# AI Recommendations
# -----------------------------
st.subheader("🤖 AI-Assisted Product Recommendations")

recommendations = filtered_df.sort_values(
    "AI Priority Score",
    ascending=False
).head(5)[
    [
        "Feature Name",
        "AI Priority Score",
        "RICE Score",
        "Customer Impact Score",
        "Business Value Score",
        "Product Manager Decision"
    ]
]

st.dataframe(
    recommendations,
    use_container_width=True,
    hide_index=True
)

# -----------------------------
# Complete Feature Table
# -----------------------------
st.subheader("📋 Complete Feature Backlog")

display_columns = [
    "Feature ID",
    "Feature Name",
    "Customer Segment",
    "Number of Customer Requests",
    "Customer Impact Score",
    "Business Value Score",
    "Development Effort",
    "Technical Risk",
    "RICE Score",
    "AI Priority Score",
    "Final Priority Score",
    "MoSCoW Category",
    "Kano Category",
    "Product Manager Decision",
    "Roadmap Quarter",
    "Feature Status"
]

st.dataframe(
    filtered_df[display_columns].sort_values(
        "Final Priority Score",
        ascending=False
    ),
    use_container_width=True,
    hide_index=True
)

# -----------------------------
# Download Dataset
# -----------------------------
st.download_button(
    label="📥 Download Feature Dataset",
    data=filtered_df.to_csv(index=False),
    file_name="feature_prioritization_dataset.csv",
    mime="text/csv"
)

st.success(
    "Dashboard successfully loaded. AI scores are decision-support recommendations; "
    "the Product Manager makes the final prioritization decision."
)