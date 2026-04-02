import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.markdown("""
    <style>
    /* Hide hamburger menu */
    #MainMenu {visibility: hidden;}

    /* Hide footer */
    footer {visibility: hidden;}

    /* Hide header (Deploy bar) */
    header {visibility: hidden;}

    /* Remove top padding */
    .block-container {
        padding-top: 0rem;
    }
    </style>
""", unsafe_allow_html=True)

st.set_page_config(
    page_title="Business Sales Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------
# Custom Light Dashboard CSS
# -----------------------------
st.markdown("""
<style>
    .stApp {
        background-color: #f4f5f7;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #ffffff 0%, #f5f3ff 100%);
        border-right: 1px solid #e5e7eb;
    }

    .block-container {
        padding-top: 1rem;
        padding-bottom: 1rem;
        max-width: 100%;
    }

    .dashboard-title {
        font-size: 40px;
        font-weight: 700;
        color: #3b2f63;
        margin-bottom: 0.2rem;
    }

    .dashboard-subtitle {
        font-size: 14px;
        color: #6b7280;
        margin-bottom: 1rem;
    }

    .kpi-card {
        background: #ffffff;
        border-radius: 18px;
        padding: 14px 16px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.06);
        border: 1px solid #ececf3;
        min-height: 110px;
    }

    .kpi-title {
        font-size: 13px;
        color: #7c7f8a;
        margin-bottom: 8px;
        font-weight: 600;
    }

    .kpi-value {
        font-size: 28px;
        font-weight: 700;
        color: #5b3cc4;
        line-height: 1.1;
    }

    .kpi-sub {
        font-size: 12px;
        color: #8b8fa3;
        margin-top: 8px;
    }

    .tile-card {
        background: #ffffff;
        border-radius: 18px;
        padding: 10px 12px 4px 12px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.06);
        border: 1px solid #ececf3;
        margin-bottom: 12px;
    }

    .mini-card {
        background: #ffffff;
        border-radius: 18px;
        padding: 12px 14px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.06);
        border: 1px solid #ececf3;
        min-height: 120px;
    }

    .mini-title {
        font-size: 12px;
        color: #7c7f8a;
        font-weight: 600;
    }

    .mini-value {
        font-size: 24px;
        color: #5b3cc4;
        font-weight: 700;
        margin-top: 8px;
    }

    .stMetric {
        background: white;
        border-radius: 18px;
        padding: 10px;
        border: 1px solid #ececf3;
        box-shadow: 0 2px 10px rgba(0,0,0,0.06);
    }

    div[data-testid="stPlotlyChart"] {
        background: transparent;
    }

    .small-note {
        color: #8b8fa3;
        font-size: 11px;
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------
# Load Data
# -----------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("data/superstore.csv", encoding="latin1")
    df.columns = df.columns.str.strip()
    df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")
    df["Sales"] = pd.to_numeric(df["Sales"], errors="coerce")
    df["Profit"] = pd.to_numeric(df["Profit"], errors="coerce")
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
    df = df.dropna(subset=["Order Date", "Sales", "Profit", "Category", "Region", "Product Name"])
    df["Month-Year"] = df["Order Date"].dt.to_period("M").astype(str)
    df["Year"] = df["Order Date"].dt.year
    return df

df = load_data()

# -----------------------------
# Sidebar
# -----------------------------
st.sidebar.markdown("## Filters")

regions = st.sidebar.multiselect(
    "Region",
    sorted(df["Region"].unique()),
    default=sorted(df["Region"].unique())
)

categories = st.sidebar.multiselect(
    "Category",
    sorted(df["Category"].unique()),
    default=sorted(df["Category"].unique())
)

segments = st.sidebar.multiselect(
    "Segment",
    sorted(df["Segment"].unique()),
    default=sorted(df["Segment"].unique())
)

filtered_df = df[
    (df["Region"].isin(regions)) &
    (df["Category"].isin(categories)) &
    (df["Segment"].isin(segments))
]

# -----------------------------
# KPIs
# -----------------------------
total_sales = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
total_orders = filtered_df.shape[0]
avg_sales = filtered_df["Sales"].mean()
total_qty = filtered_df["Quantity"].sum()
profit_pct = (total_profit / total_sales * 100) if total_sales else 0

best_category = filtered_df.groupby("Category")["Sales"].sum().idxmax()
best_region = filtered_df.groupby("Region")["Sales"].sum().idxmax()
top_product = filtered_df.groupby("Product Name")["Sales"].sum().idxmax()

# -----------------------------
# Header
# -----------------------------
st.markdown("<div class='dashboard-title'>Business Sales Performance Dashboard</div>", unsafe_allow_html=True)
st.markdown("<div class='dashboard-subtitle'>Interactive sales analytics dashboard with premium light layout</div>", unsafe_allow_html=True)

# -----------------------------
# Top Row
# -----------------------------
r1c1, r1c2, r1c4, r1c5 = st.columns([1.5, 1.5, 1.2, 1.2])

with r1c1:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-title">Total Earnings</div>
        <div class="kpi-value">{total_sales:,.0f}</div>
        <div class="kpi-sub">Based on filtered sales data</div>
    </div>
    """, unsafe_allow_html=True)

with r1c2:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-title">Total Profit</div>
        <div class="kpi-value">{total_profit:,.0f}</div>
        <div class="kpi-sub">Profit across all selected records</div>
    </div>
    """, unsafe_allow_html=True)

with r1c4:
    st.markdown(f"""
    <div class="mini-card">
        <div class="mini-title">Total Paid Orders</div>
        <div class="mini-value">{total_orders:,}</div>
        <div class="small-note">Selected records count</div>
    </div>
    """, unsafe_allow_html=True)

with r1c5:
    st.markdown(f"""
    <div class="mini-card">
        <div class="mini-title">Average Sales</div>
        <div class="mini-value">{avg_sales:,.0f}</div>
        <div class="small-note">Average sales per order</div>
    </div>
    """, unsafe_allow_html=True)

# -----------------------------
# Second Row
# -----------------------------
r2c1, r2c2, r2c3, r2c4, r2c5 = st.columns([1.25, 1.5, 1.1, 1.4, 1.05])

with r2c1:
    region_sales = filtered_df.groupby("Region", as_index=False)["Sales"].sum()
    fig_region_donut = px.pie(
        region_sales, names="Region", values="Sales", hole=0.72,
        title="Regional Sales Share"
    )
    fig_region_donut.update_traces(marker=dict(colors=["#7c4dff", "#9f7aea", "#c4b5fd", "#ddd6fe"]))
    fig_region_donut.update_layout(
        height=260, margin=dict(l=10, r=10, t=40, b=10),
        paper_bgcolor="white", title_font=dict(size=13, color="#4b5563")
    )
    st.markdown("<div class='tile-card'>", unsafe_allow_html=True)
    st.plotly_chart(fig_region_donut, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with r2c2:
    category_sales = filtered_df.groupby("Category", as_index=False)["Sales"].sum()
    fig_bubble = px.scatter(
        category_sales, x="Category", y="Sales", size="Sales", color="Category",
        title="Category Sales Distribution", size_max=40,
        color_discrete_sequence=["#7c4dff", "#a78bfa", "#c4b5fd"]
    )
    fig_bubble.update_layout(
        height=260, margin=dict(l=10, r=10, t=40, b=10),
        paper_bgcolor="white", plot_bgcolor="white",
        title_font=dict(size=13, color="#4b5563"),
        xaxis_title=None, yaxis_title=None, showlegend=False
    )
    st.markdown("<div class='tile-card'>", unsafe_allow_html=True)
    st.plotly_chart(fig_bubble, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with r2c3:
    st.markdown(f"""
    <div class="mini-card">
        <div class="mini-title">Quantity Sold</div>
        <div class="mini-value">{total_qty:,}</div>
        <div class="small-note">Total units sold</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown(f"""
    <div style="height:10px"></div>
    <div class="mini-card">
        <div class="mini-title">Profit %</div>
        <div class="mini-value">{profit_pct:.1f}%</div>
        <div class="small-note">Profit as % of sales</div>
    </div>
    """, unsafe_allow_html=True)

with r2c4:
    top_products = filtered_df.groupby("Product Name", as_index=False)["Sales"].sum().sort_values(by="Sales", ascending=False).head(6)
    fig_top = px.bar(
        top_products.sort_values(by="Sales"),
        x="Sales", y="Product Name", orientation="h",
        title="Top Selling Products"
    )
    fig_top.update_traces(marker_color="#7c4dff")
    fig_top.update_layout(
        height=260, margin=dict(l=10, r=10, t=40, b=10),
        paper_bgcolor="white", plot_bgcolor="white",
        title_font=dict(size=13, color="#4b5563"),
        xaxis_title=None, yaxis_title=None
    )
    st.markdown("<div class='tile-card'>", unsafe_allow_html=True)
    st.plotly_chart(fig_top, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with r2c5:
    region_profit = filtered_df.groupby("Region", as_index=False)["Profit"].sum()
    fig_radar = go.Figure()
    fig_radar.add_trace(go.Scatterpolar(
        r=region_profit["Profit"],
        theta=region_profit["Region"],
        fill='toself',
        line_color="#7c4dff"
    ))
    fig_radar.update_layout(
        title="Profit by Region",
        height=260,
        margin=dict(l=10, r=10, t=40, b=10),
        paper_bgcolor="white",
        polar=dict(bgcolor="white"),
        title_font=dict(size=13, color="#4b5563"),
        showlegend=False
    )
    st.markdown("<div class='tile-card'>", unsafe_allow_html=True)
    st.plotly_chart(fig_radar, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

# -----------------------------
# Third Row
# -----------------------------
r3c1, r3c2, r3c3, r3c4, r3c5 = st.columns([1.3, 1.15, 1.5, 1.25, 1.1])

with r3c1:
    seg_sales = filtered_df.groupby("Segment", as_index=False)["Sales"].sum().sort_values(by="Sales", ascending=False)
    fig_seg = px.bar(
        seg_sales, x="Segment", y="Sales", title="Sales by Segment",
        color="Segment",
        color_discrete_sequence=["#7c4dff", "#a78bfa", "#c4b5fd"]
    )
    fig_seg.update_layout(
        height=250, margin=dict(l=10, r=10, t=40, b=10),
        paper_bgcolor="white", plot_bgcolor="white",
        title_font=dict(size=13, color="#4b5563"),
        showlegend=False, xaxis_title=None, yaxis_title=None
    )
    st.markdown("<div class='tile-card'>", unsafe_allow_html=True)
    st.plotly_chart(fig_seg, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with r3c2:
    st.markdown(f"""
    <div class="mini-card">
        <div class="mini-title">Best Region</div>
        <div class="mini-value">{best_region}</div>
        <div class="small-note">Highest sales region</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown(f"""
    <div style="height:10px"></div>
    <div class="mini-card">
        <div class="mini-title">Best Category</div>
        <div class="mini-value">{best_category}</div>
        <div class="small-note">Highest sales category</div>
    </div>
    """, unsafe_allow_html=True)

with r3c3:
    monthly_profit = filtered_df.groupby("Month-Year", as_index=False)["Profit"].sum()
    fig_profit = px.bar(
        monthly_profit.tail(12), x="Month-Year", y="Profit",
        title="Monthly Profit Trend"
    )
    fig_profit.update_traces(marker_color="#7c4dff")
    fig_profit.update_layout(
        height=250, margin=dict(l=10, r=10, t=40, b=10),
        paper_bgcolor="white", plot_bgcolor="white",
        title_font=dict(size=13, color="#4b5563"),
        xaxis_title=None, yaxis_title=None
    )
    st.markdown("<div class='tile-card'>", unsafe_allow_html=True)
    st.plotly_chart(fig_profit, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with r3c4:
    subcat = filtered_df.groupby("Sub-Category", as_index=False)["Sales"].sum().sort_values(by="Sales", ascending=False).head(8)
    fig_sub = px.line(
        subcat, x="Sub-Category", y="Sales", markers=True,
        title="Top Sub-Categories"
    )
    fig_sub.update_traces(line=dict(color="#7c4dff", width=3))
    fig_sub.update_layout(
        height=250, margin=dict(l=10, r=10, t=40, b=10),
        paper_bgcolor="white", plot_bgcolor="white",
        title_font=dict(size=13, color="#4b5563"),
        xaxis_title=None, yaxis_title=None
    )
    st.markdown("<div class='tile-card'>", unsafe_allow_html=True)
    st.plotly_chart(fig_sub, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with r3c5:
    cat_profit = filtered_df.groupby("Category", as_index=False)["Profit"].sum()
    fig_profit_donut = px.pie(
        cat_profit, names="Category", values="Profit", hole=0.72,
        title="Profit Mix"
    )
    fig_profit_donut.update_traces(marker=dict(colors=["#7c4dff", "#a78bfa", "#ddd6fe"]))
    fig_profit_donut.update_layout(
        height=250, margin=dict(l=10, r=10, t=40, b=10),
        paper_bgcolor="white", title_font=dict(size=13, color="#4b5563")
    )
    st.markdown("<div class='tile-card'>", unsafe_allow_html=True)
    st.plotly_chart(fig_profit_donut, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

# -----------------------------
# Fourth Row
# -----------------------------
r4c1, r4c2, r4c3 = st.columns([2.2, 1.1, 1.7])

with r4c1:
    year_region = filtered_df.groupby(["Year", "Region"], as_index=False)["Sales"].sum()
    fig_multi = px.line(
        year_region, x="Year", y="Sales", color="Region",
        title="Yearly Sales by Region",
        color_discrete_sequence=["#7c4dff", "#a78bfa", "#c4b5fd", "#ddd6fe"]
    )
    fig_multi.update_layout(
        height=280, margin=dict(l=10, r=10, t=40, b=10),
        paper_bgcolor="white", plot_bgcolor="white",
        title_font=dict(size=13, color="#4b5563"),
        xaxis_title=None, yaxis_title=None
    )
    st.markdown("<div class='tile-card'>", unsafe_allow_html=True)
    st.plotly_chart(fig_multi, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with r4c2:
    monthly_sales = filtered_df.groupby("Month-Year", as_index=False)["Sales"].sum()

    fig_month = px.line(
        monthly_sales,
        x="Month-Year",
        y="Sales",
        markers=True,
        title="Total Earnings by Months"
    )

    fig_month.update_traces(line=dict(color="#7c4dff", width=3))

    fig_month.update_layout(
        height=280,
        margin=dict(l=10, r=10, t=40, b=10),
        paper_bgcolor="white",
        plot_bgcolor="white",
        title_font=dict(size=13, color="#4b5563"),
        xaxis_title=None,
        yaxis_title=None
    )

    st.markdown("<div class='tile-card'>", unsafe_allow_html=True)
    st.plotly_chart(fig_month, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with r4c3:
    year_cat = filtered_df.groupby(["Year", "Category"], as_index=False)["Sales"].sum()
    fig_area = px.area(
        year_cat, x="Year", y="Sales", color="Category",
        title="Sales by Category Over Years",
        color_discrete_sequence=["#7c4dff", "#a78bfa", "#ddd6fe"]
    )
    fig_area.update_layout(
        height=280, margin=dict(l=10, r=10, t=40, b=10),
        paper_bgcolor="white", plot_bgcolor="white",
        title_font=dict(size=13, color="#4b5563"),
        xaxis_title=None, yaxis_title=None
    )
    st.markdown("<div class='tile-card'>", unsafe_allow_html=True)
    st.plotly_chart(fig_area, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)