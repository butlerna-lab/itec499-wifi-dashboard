from pathlib import Path

import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

from utils.data_loader import load_survey


PROJECT_ROOT = Path(__file__).resolve().parent
DATA_PATH = PROJECT_ROOT / "data" / "wifi_survey_synthetic.csv"

CHART_COLORS = ["#e5d9f2", "#f5efff", "#cdc1ff", "#a594f9", "#7371fc"]
RATING_COLORS = ["#f5efff", "#e5d9f2", "#cdc1ff", "#a594f9", "#7371fc"]

st.set_page_config(
    page_title="Campus Wi-Fi Reliability Analytics",
    page_icon="📶",
    layout="wide",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DotGothic16&family=Space+Mono:wght@400;700&display=swap');
    html, body, .stApp, .stApp p, .stApp label, .stApp input,
    .stApp button, .stApp select, .stApp textarea,
    [data-testid="stMetric"], [data-baseweb="select"],
    [data-testid="stDataFrame"] {
        font-family: 'Space Mono', monospace;
    }
    .stApp h1, .stApp h2, .stApp h3, .dashboard-hero h1 {
        font-family: 'DotGothic16', sans-serif;
        font-weight: 400;
        letter-spacing: 0.02em;
    }
    .stApp {background: #211741; color: #292344;}
    [data-testid="stHeader"] {background: #211741;}
    .block-container {max-width: 1440px; padding-top: 2rem; padding-bottom: 3rem;}
    h1, h2, h3 {color: #292344; letter-spacing: -0.025em;}
    h3 {font-size: 1.15rem !important;}
    [data-testid="stCaptionContainer"] {color: #514867;}
    .dashboard-hero {
        background: linear-gradient(110deg, #e5d9f2, #cdc1ff);
        border: 1px solid #a594f9; border-left: 7px solid #f2cf66; border-radius: 22px;
        padding: 30px 32px; margin-bottom: 16px;
        box-shadow: 0 8px 24px #7371fc12;
    }
    .dashboard-hero .eyebrow {font-size: .75rem; font-weight: 750; letter-spacing: .14em; text-transform: uppercase;}
    .dashboard-hero h1 {font-size: clamp(1.8rem, 3vw, 2.7rem); line-height: 1.15; margin: 12px 0; padding: 0;}
    .dashboard-hero p {margin: 0; color: #514867;}
    .dashboard-hero .badge {display: inline-block; background: #fff1b8; border-radius: 20px; padding: 5px 12px; margin-top: 18px; font-size: .8rem;}
    [data-testid="stVerticalBlockBorderWrapper"] > div {
        border-color: #cdc1ff !important; border-radius: 18px !important;
        background: #f5efff; box-shadow: 0 4px 18px #7371fc0a;
    }
    [data-baseweb="select"] > div {background-color: #f5efff; border-color: #a594f9; border-radius: 10px; color: #292344;}
    [data-baseweb="tag"] {background-color: #fff1b8; color: #292344;}
    [data-baseweb="select"]:focus-within > div {border-color: #c59a24; box-shadow: 0 0 0 2px #fff1b8;}
    [data-testid="stWidgetLabel"] p {color: #292344; font-weight: 600;}
    [data-testid="stExpander"] {background: #f5efff; border-radius: 16px; border-color: #cdc1ff;}
    [data-testid="stDataFrame"] {border: 1px solid #cdc1ff; border-radius: 10px;}
    [data-testid="stAlert"] {border-radius: 12px;}
    [data-testid="stPlotlyChart"] {
        background: #292344;
        border: 2px solid #a594f9;
        border-radius: 16px;
        padding: 8px;
        overflow: hidden;
        box-shadow: 0 5px 16px #29234420;
    }
    @media (max-width: 640px) {
        .block-container {padding: 1rem;}
        .dashboard-hero {padding: 22px;}
    }
    </style>
    <div class="dashboard-hero">
        <div class="eyebrow">Trinity Washington University / ITEC 499</div>
        <h1>Campus Wi-Fi Reliability<br>Analytics Dashboard</h1>
        <p>Explore student perspectives on speed, reliability, and satisfaction.</p>
        <span class="badge">Survey-reported experiences</span>
    </div>
    """,
    unsafe_allow_html=True,
)

pio.templates["campus"] = go.layout.Template(
    layout=go.Layout(
        paper_bgcolor="#f5efff",
        plot_bgcolor="#f5efff",
        font=dict(family="Space Mono, monospace", color="#292344", size=13),
        colorway=CHART_COLORS,
        xaxis=dict(gridcolor="#e5d9f2", zerolinecolor="#cdc1ff", automargin=True),
        yaxis=dict(gridcolor="#e5d9f2", zerolinecolor="#cdc1ff", automargin=True),
        margin=dict(l=30, r=24, t=30, b=40),
        legend=dict(title_text="", bgcolor="#f5efff"),
        hoverlabel=dict(bgcolor="#f5efff", font_color="#292344"),
    )
)
px.defaults.template = "campus"


def render_chart(figure, **kwargs):
    """Keep labels readable against framed, dark purple chart backgrounds."""
    light = "#ffffff"
    background = "#292344"
    figure.update_layout(
        paper_bgcolor=background,
        plot_bgcolor=background,
        font=dict(family="Space Mono, monospace", color=light, size=14),
        title_font=dict(color=light),
        legend=dict(
            font=dict(color=light, size=13),
            title=dict(font=dict(color=light)),
            bgcolor="#393056",
            bordercolor="#a594f9",
            borderwidth=1,
            itemsizing="constant",
        ),
        coloraxis_colorbar=dict(
            tickfont=dict(color=light, size=12),
            title=dict(font=dict(color=light, size=13)),
            outlinewidth=1,
            outlinecolor="#a594f9",
            thickness=14,
        ),
        hoverlabel=dict(bgcolor=background, font=dict(color=light, size=13)),
        height=420,
    )
    figure.update_xaxes(
        tickfont=dict(color=light, size=12), title_font=dict(color=light),
        showline=True, mirror=True, linecolor="#a594f9", gridcolor="#49405f",
        zerolinecolor="#49405f",
    )
    figure.update_yaxes(
        tickfont=dict(color=light, size=12), title_font=dict(color=light),
        showline=True, mirror=True, linecolor="#a594f9", gridcolor="#49405f",
        zerolinecolor="#49405f",
    )
    figure.update_annotations(font_color=light)
    for trace in figure.data:
        if trace.type == "bar":
            trace.update(marker_line_color="#e5d9f2", marker_line_width=1)
        elif trace.type == "box":
            trace.update(line=dict(color="#a594f9", width=2), fillcolor="#cdc1ff")
        elif trace.type == "pie":
            trace.update(textfont=dict(color=light, size=13), textposition="outside",
                         marker_line_color=background, marker_line_width=3)
        elif trace.type == "heatmap":
            # Cell fills are pale, so keep cell values dark for contrast.
            trace.update(textfont=dict(color="#292344", size=13), xgap=3, ygap=3)
    st.plotly_chart(figure, **kwargs)

try:
    survey = load_survey(DATA_PATH)
except (FileNotFoundError, ValueError) as error:
    st.error(f"Unable to load the survey dataset: {error}")
    st.stop()

with st.container(border=True):
    st.subheader("Filters")
    location_filter, device_filter, time_filter = st.columns(3)
    with location_filter:
        selected_locations = st.multiselect(
            "Campus location",
            options=sorted(survey["location"].dropna().unique().tolist()),
        )
    with device_filter:
        selected_devices = st.multiselect(
            "Device type",
            options=sorted(survey["device_type"].dropna().unique().tolist()),
        )
    with time_filter:
        selected_time_periods = st.multiselect(
            "Time period",
            options=sorted(survey["time_period"].dropna().unique().tolist()),
        )

filtered = survey
if selected_locations:
    filtered = filtered[filtered["location"].isin(selected_locations)]
if selected_devices:
    filtered = filtered[filtered["device_type"].isin(selected_devices)]
if selected_time_periods:
    filtered = filtered[filtered["time_period"].isin(selected_time_periods)]

if filtered.empty:
    st.info("No survey responses match the selected filters.")
    st.stop()

st.markdown(
    """
    <style>
    [data-testid="stMetric"] {
        background-color: #f5efff;
        border: 1px solid #e5d9f2;
        border-top: 5px solid #f2cf66;
        border-radius: 12px;
        padding: 16px;
    }
    [data-testid="stMetric"] [data-testid="stMetricLabel"],
    [data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: #292344;
    }
    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(2) [data-testid="stMetric"] {
        background-color: #e5d9f2;
        border-top-color: #7371fc;
    }
    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(3) [data-testid="stMetric"] {
        background-color: #cdc1ff;
        border-top-color: #f2cf66;
    }
    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(4) [data-testid="stMetric"] {
        background-color: #a594f9;
        border-top-color: #7371fc;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

metric_columns = st.columns(4)
metric_columns[0].metric("Survey responses", f"{len(filtered):,}")
metric_columns[1].metric(
    "Average speed rating",
    f"{filtered['speed_rating'].mean():.2f} / 5",
)
metric_columns[2].metric(
    "Average reliability rating",
    f"{filtered['reliability_rating'].mean():.2f} / 5",
)
metric_columns[3].metric(
    "Average satisfaction rating",
    f"{filtered['satisfaction_rating'].mean():.2f} / 5",
)

left_chart, right_chart = st.columns(2)

location_summary = (
    filtered.groupby("location", as_index=False)
    .agg(
        average_speed=("speed_rating", "mean"),
        average_reliability=("reliability_rating", "mean"),
    )
    .melt(
        id_vars="location",
        var_name="measure",
        value_name="average_rating",
    )
)
with left_chart, st.container(border=True):
    st.subheader("Speed and reliability by location")
    st.caption("Compare average student-reported speed and reliability ratings across campus locations. Higher ratings indicate a better experience on a 1-5 scale.")
    render_chart(
        px.bar(
            location_summary,
            x="location",
            y="average_rating",
            color="measure",
            color_discrete_map={
                "average_speed": "#7371fc",
                "average_reliability": "#cdc1ff",
            },
            barmode="group",
            range_y=[0, 5],
            labels={
                "location": "Campus location",
                "average_rating": "Average rating (1–5)",
                "measure": "Measure",
            },
        ),
        width="stretch",
        theme=None,
    )

with right_chart, st.container(border=True):
    st.subheader("Satisfaction spread by location")
    st.caption("Boxes show the middle half of ratings; the center line is the median.")
    render_chart(
        px.box(
            filtered,
            x="location",
            y="satisfaction_rating",
            points=False,
            color_discrete_sequence=["#a594f9"],
            range_y=[0.5, 5.5],
            labels={
                "location": "Campus location",
                "satisfaction_rating": "Satisfaction rating (1-5)",
            },
        ),
        width="stretch",
        theme=None,
    )

device_chart, time_chart = st.columns(2)
device_counts = (
    filtered["device_type"]
    .value_counts()
    .rename_axis("device_type")
    .reset_index(name="responses")
)
with device_chart, st.container(border=True):
    st.subheader("Share of responses by device type")
    st.caption("Each slice shows the percentage of survey responses for a device type. Percentages reflect the currently selected filters.")
    render_chart(
        px.pie(
            device_counts,
            names="device_type",
            values="responses",
            hole=0.5,
            color_discrete_map=dict(zip(sorted(survey["device_type"].dropna().unique()), CHART_COLORS)),
            labels={"device_type": "Device type", "responses": "Responses"},
        ).update_traces(textinfo="percent+label", textfont_color="#292344", marker_line_color="#f5efff", marker_line_width=2),
        width="stretch",
        theme=None,
    )

with time_chart, st.container(border=True):
    st.subheader("Satisfaction by location and time period")
    st.caption("Each cell shows the average rating (1-5). Blank cells have no valid ratings.")
    satisfaction_grid = filtered.pivot_table(
        index="location",
        columns="time_period",
        values="satisfaction_rating",
        aggfunc="mean",
    )
    if satisfaction_grid.empty:
        st.info("No valid satisfaction ratings are available for this selection.")
    else:
        render_chart(
            px.imshow(
                satisfaction_grid,
                text_auto=".2f",
                aspect="auto",
                zmin=1,
                zmax=5,
                color_continuous_scale=RATING_COLORS,
                labels={
                    "x": "Time period",
                    "y": "Campus location",
                    "color": "Average satisfaction",
                },
            ).update_xaxes(title_text=None).update_yaxes(title_text=None),
            width="stretch",
            theme=None,
        )

with st.container(border=True):
    st.subheader("Student comments by campus location")
    st.caption(
        "Survey comments follow the campus location, device type, and time period filters. "
        "With no location selected, all locations are shown. Blank comments are omitted."
    )
    comment_text = filtered["comments"].astype("string").fillna("").str.strip()
    comments = filtered.loc[comment_text.ne(""), ["location"]].copy()
    comments["comment"] = comment_text.loc[comments.index]
    st.caption(f"{len(comments):,} nonblank comments across the selected responses.")
    if comments.empty:
        st.info("No comments are available for the selected filters.")
    else:
        for location in sorted(filtered["location"].dropna().unique()):
            location_comments = comments.loc[comments["location"].eq(location), "comment"]
            with st.expander(f"{location} ({len(location_comments):,} comments)", expanded=True):
                if location_comments.empty:
                    st.info("No comments are available for this location and filter selection.")
                else:
                    with st.container(height=260):
                        for number, comment in enumerate(location_comments, start=1):
                            st.text(f"{number}. {comment}")

with st.expander("Preview survey fields (comments are not shown)"):
    st.dataframe(
        filtered.drop(columns=["comments"], errors="ignore"),
        width="stretch",
        hide_index=True,
    )

st.markdown(
    '<p style="color: #e5d9f2; font-size: 0.85rem;">'
    'Interpret results as voluntary student reports. A small or nonrepresentative '
    'sample cannot establish technical network performance or prove causation.</p>',
    unsafe_allow_html=True,
)
