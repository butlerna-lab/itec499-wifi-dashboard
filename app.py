from pathlib import Path
from html import escape

import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
from plotly.subplots import make_subplots
import streamlit as st

from utils.data_loader import load_survey
from analysis.survey_analysis import analyze_frame
from utils.analysis import (
    correlation_analysis, issue_frequency_by_location,
    satisfaction_by_device, regression_analysis, FREQUENCIES,
)


PROJECT_ROOT = Path(__file__).resolve().parent
DATA_PATH = PROJECT_ROOT / "data" / "wifi_survey_synthetic.csv"

CHART_COLORS = ["#d9d9f2", "#efefff", "#c2c1ff", "#9694f9", "#7371fc"]
RATING_COLORS = ["#030311", "#090924", "#212052", "#7371fc", "#e0dffe"]

st.set_page_config(
    page_title="Campus Wi-Fi Reliability Analytics",
    page_icon="\U0001f4f6",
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
    .stApp {background: #181741; color: #ffffff;}
    [data-testid="stHeader"] {background: #181741;}
    .block-container {max-width: 1440px; padding-top: 2rem; padding-bottom: 3rem;}
    h1, h2, h3 {color: #ffffff; letter-spacing: -0.025em;}
    h3 {font-size: 1.15rem !important;}
    [data-testid="stCaptionContainer"] {color: #ffffff;}
    .dashboard-hero {
        background: linear-gradient(110deg, #313056, #3a396b);
        border: 1px solid #f2cf66; border-left: 7px solid #f2cf66; border-radius: 22px;
        padding: 30px 32px; margin-bottom: 16px;
        box-shadow: 0 8px 24px #7371fc12;
    }
    .dashboard-hero .eyebrow {font-size: .75rem; font-weight: 750; letter-spacing: .14em; text-transform: uppercase;}
    .dashboard-hero h1 {font-size: clamp(1.8rem, 3vw, 2.7rem); line-height: 1.15; margin: 12px 0; padding: 0;}
    .dashboard-hero p {margin: 0; color: #ffffff;}
    .dashboard-hero .badge {display: inline-block; background: #313056; border-radius: 20px; padding: 5px 12px; margin-top: 18px; font-size: .8rem;}
    [data-testid="stVerticalBlockBorderWrapper"] > div {
        border-color: #f2cf66 !important; border-radius: 18px !important;
        background: #313056; box-shadow: 0 4px 18px #7371fc0a;
    }
    [data-baseweb="select"] > div {background-color: #313056; border-color: #9694f9; border-radius: 10px; color: #ffffff;}
    [data-baseweb="tag"] {background-color: #313056; color: #ffffff;}
    [data-baseweb="select"]:focus-within > div {border-color: #c59a24; box-shadow: 0 0 0 2px #fff1b8;}
    [data-testid="stWidgetLabel"] p {color: #ffffff; font-weight: 600;}
    [data-testid="stExpander"] {background: #313056; border-radius: 16px; border-color: #f2cf66;}
    [data-testid="stDataFrame"] {border: 1px solid #f2cf66; border-radius: 10px;}
    [data-testid="stAlert"] {border-radius: 12px;}
    [data-testid="stPlotlyChart"] {
        background: #242344;
        border: 2px solid #f2cf66;
        border-radius: 16px;
        padding: 8px;
        overflow: hidden;
        box-shadow: 0 5px 16px #24234420;
    }
    @media (max-width: 640px) {
        .block-container {padding: 1rem;}
        .dashboard-hero {padding: 22px;}
    }
    </style>
    <div class="dashboard-hero">
        <div class="eyebrow">Trinity Washington University / ITEC 499</div>
        <h1>Campus Wi-Fi Reliability<br>Analytics Dashboard</h1>
        <p>A campus-wide look at Wi-Fi experiences, brought to life with generated survey data.</p>
        <span class="badge">Generated survey data</span>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    "<style>" + (PROJECT_ROOT / "assets" / "arcade.css").read_text(encoding="utf-8") + "</style>",
    unsafe_allow_html=True,
)

st.html(
    (PROJECT_ROOT / "assets" / "star_trail.html").read_text(encoding="utf-8"),
    unsafe_allow_javascript=True,
)

pio.templates["campus"] = go.layout.Template(
    layout=go.Layout(
        paper_bgcolor="#efefff",
        plot_bgcolor="#efefff",
        font=dict(family="Space Mono, monospace", color="#ffffff", size=13),
        colorway=CHART_COLORS,
        xaxis=dict(gridcolor="#d9d9f2", zerolinecolor="#c2c1ff", automargin=True),
        yaxis=dict(gridcolor="#d9d9f2", zerolinecolor="#c2c1ff", automargin=True),
        margin=dict(l=30, r=24, t=30, b=40),
        legend=dict(title_text="", bgcolor="#efefff"),
        hoverlabel=dict(bgcolor="#efefff", font_color="#ffffff"),
    )
)
px.defaults.template = "campus"


def render_chart(figure, *, key, **kwargs):
    """Keep labels readable against framed, dark purple chart backgrounds."""
    light = "#ffffff"
    background = "#242344"
    figure.update_layout(
        paper_bgcolor=background,
        plot_bgcolor=background,
        font=dict(family="Space Mono, monospace", color=light, size=14),
        title_font=dict(color=light),
        legend=dict(
            font=dict(color=light, size=13),
            title=dict(font=dict(color=light)),
            bgcolor="#313056",
            bordercolor="#9694f9",
            borderwidth=1,
            itemsizing="constant",
        ),
        coloraxis_colorbar=dict(
            tickfont=dict(color=light, size=12),
            tickmode="array",
            tickvals=[1, 2, 3, 4, 5],
            tickformat=".0f",
            title=dict(font=dict(color=light, size=13)),
            outlinewidth=1,
            outlinecolor="#9694f9",
            thickness=14,
        ),
        hoverlabel=dict(
            bgcolor="#181741",
            bordercolor="#f2cf66",
            font=dict(family="Space Mono, monospace", color=light, size=13),
            align="left",
            namelength=-1,
        ),
        height=420,
    )
    figure.update_xaxes(
        tickfont=dict(color=light, size=12), title_font=dict(color=light),
        showline=True, mirror=True, linecolor="#9694f9", showgrid=False, zeroline=False,
        zerolinecolor="#41405f",
    )
    figure.update_yaxes(
        tickfont=dict(color=light, size=12), title_font=dict(color=light),
        showline=True, mirror=True, linecolor="#9694f9", showgrid=False, zeroline=False,
        zerolinecolor="#41405f",
    )
    figure.update_annotations(font_color=light)
    for trace in figure.data:
        if trace.type == "bar":
            trace.update(marker_line_color="#d9d9f2", marker_line_width=1,
                         hovertemplate="<b>%{x}</b><br>%{y:.2f} / 5<extra></extra>")
        elif trace.type == "box":
            trace.update(line=dict(color="#9694f9", width=2), fillcolor="#c2c1ff",
                         hovertemplate="<b>%{x}</b><br>%{y} / 5<extra></extra>")
        elif trace.type == "pie":
            trace.update(textfont=dict(color=light, size=13), textposition="outside",
                         marker_line_width=0,
                         hovertemplate="<b>%{label}</b><br>%{value:,}<br>%{percent:.1%}<extra></extra>")
        elif trace.type == "heatmap":
            trace.update(textfont=dict(color=light, size=13, shadow="0 1px 3px #181741, 0 0 3px #181741"), xgap=3, ygap=3,
                         hovertemplate="<b>%{y}</b><br>%{x}<br>%{z:.2f} / 5<extra></extra>")
    figure.update_traces(hovertemplate=None, hoverinfo="skip")
    figure.update_layout(hovermode=False)
    st.plotly_chart(figure, key=key, **kwargs)

try:
    survey = load_survey(DATA_PATH)
except (FileNotFoundError, ValueError) as error:
    st.error(f"Unable to load the survey dataset: {error}")
    st.stop()

with st.container(border=True):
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
        background-color: #313056;
        border: 1px solid #f2cf66;
        border-top: 5px solid #f2cf66;
        border-radius: 12px;
        padding: 16px;
    }
    [data-testid="stMetric"] [data-testid="stMetricLabel"],
    [data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: #ffffff;
    }
    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(2) [data-testid="stMetric"] {
        background-color: #313056;
        border-top-color: #f2cf66;
    }
    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(3) [data-testid="stMetric"] {
        background-color: #313056;
        border-top-color: #f2cf66;
    }
    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(4) [data-testid="stMetric"] {
        background-color: #313056;
        border-top-color: #f2cf66;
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
with left_chart, st.container(border=True, key="speed-panel"):
    st.subheader("Speed and reliability by location")
    st.caption("See how Wi-Fi speed and reliability compare from one campus location to another, using average ratings.")
    render_chart(
        px.bar(
            location_summary,
            x="location",
            y="average_rating",
            color="measure",
            color_discrete_map={
                "average_speed": "#9694f9",
                "average_reliability": "#F6DE95",
            },
            barmode="group",
            range_y=[0, 5],
            labels={
                "location": "Campus location",
                "average_rating": "Average rating",
                "measure": "Measure",
            },
        ).update_xaxes(title_text=None).update_layout(
            legend=dict(title_text="", orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
            margin=dict(t=70),
        ),
        width="stretch",
        theme=None,
     key="speed_reliability_by_location")

with right_chart, st.container(border=True, key="satisfaction-panel"):
    st.subheader("Satisfaction spread by location")
    st.caption("See how closely satisfaction ratings agree at each location. Each box holds the middle half; its center line marks the median.")
    render_chart(
        px.box(
            filtered,
            x="location",
            y="satisfaction_rating",
            points=False,
            color_discrete_sequence=["#9694f9"],
            range_y=[0.5, 5.5],
            labels={
                "location": "Campus location",
                "satisfaction_rating": "Satisfaction rating",
            },
        ).update_xaxes(title_text=None),
        width="stretch",
        theme=None,
     key="satisfaction_box_by_location")

device_chart, time_chart = st.columns(2)
device_counts = (
    filtered["device_type"]
    .value_counts()
    .rename_axis("device_type")
    .reset_index(name="responses")
)
with device_chart, st.container(border=True, key="device-panel"):
    st.subheader("Share of responses by device type")
    st.caption("Laptops, phones, or tablets? Each slice shows how much of the selected response group uses that device.")
    render_chart(
        px.pie(
            device_counts,
            names="device_type",
            color="device_type",
            values="responses",
            hole=0.5,
            color_discrete_map={
                "Tablet": "#151452",
                "Phone": "#7371fc",
                "Laptop": "#e0dffe",
            },
            labels={"device_type": "Device type", "responses": "Responses"},
        ).update_traces(textinfo="percent+label"),
        width="stretch",
        theme=None,
     key="device_response_share")

with time_chart, st.container(border=True, key="heatmap-panel"):
    st.subheader("Satisfaction by location and time period")
    st.caption("Explore how satisfaction varies through the day. Lighter cells show higher average ratings; darker cells show lower ones. Empty cells have no ratings.")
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
            ).update_xaxes(title_text=None, side="top").update_yaxes(title_text=None),
            width="stretch",
            theme=None,
         key="satisfaction_location_time")

def render_deeper_chart(figure, *, key):
    """Style added analyses without changing the existing charts or scales."""
    figure.update_layout(
        template="campus", paper_bgcolor="#242344", plot_bgcolor="#242344",
        font=dict(family="Space Mono, monospace", color="#ffffff", size=12),
        height=440, margin=dict(l=45, r=30, t=80, b=50),
        legend=dict(
            title_text="", orientation="h", yanchor="bottom", y=1.03, x=0,
            font=dict(family="Space Mono, monospace", color="#ffffff", size=13),
            title=dict(font=dict(color="#ffffff", size=13)),
            bgcolor="#313056", bordercolor="#9694f9", borderwidth=1,
            itemsizing="constant",
        ),
        coloraxis_colorbar=dict(
            tickfont=dict(color="#ffffff", size=12),
            title=dict(font=dict(color="#ffffff", size=13)),
            outlinewidth=1, outlinecolor="#9694f9", thickness=14,
        ),
        hovermode=False,
    )
    figure.update_xaxes(showgrid=False, zeroline=False, tickfont_color="#ffffff", title_font_color="#ffffff")
    figure.update_yaxes(showgrid=False, zeroline=False, tickfont_color="#ffffff", title_font_color="#ffffff")
    figure.update_traces(hoverinfo="skip", hovertemplate=None)
    st.plotly_chart(
        figure,
        width="stretch",
        theme=None,
        key=key,
    )


with st.container(border=True, key="analysis-panel"):
    st.subheader("Explore the survey results")
    st.caption("A closer look at the generated responses in your current selection.")
    locations, correlations, frequent_issues, devices, issues = analyze_frame(filtered)
    location_tab, correlation_tab, device_tab, issue_tab = st.tabs(
        ["Location averages", "Rating relationships", "Device satisfaction", "Connection issues"]
    )
    with location_tab:
        st.subheader("Responses and satisfaction by location")
        st.caption("Bars show how many responses each location has; the line shows its average satisfaction. Read each against its own axis.")
        location_chart = make_subplots(specs=[[{"secondary_y": True}]])
        location_chart.add_trace(
            go.Bar(
                x=locations.index, y=locations["responses"], name="Response count",
                marker_color="#9694f9",
            ), secondary_y=False,
        )
        location_chart.add_trace(
            go.Scatter(
                x=locations.index, y=locations["avg_satisfaction"],
                name="Average satisfaction", mode="lines+markers",
                line=dict(color="#F6DE95", width=3),
                marker=dict(color="#F6DE95", size=9), connectgaps=False,
            ), secondary_y=True,
        )
        location_chart.update_layout(
            template="campus",
            legend=dict(title_text="", orientation="h", yanchor="bottom", y=1.02, x=0),
            margin=dict(t=70, r=75),
        )
        location_chart.update_yaxes(title_text="Response count", rangemode="tozero", secondary_y=False)
        location_chart.update_yaxes(title_text="Average satisfaction", range=[1, 5], dtick=1, secondary_y=True)
        render_chart(location_chart, width="stretch", theme=None, key="location_responses_satisfaction")
        st.caption("Compare satisfaction and reliability alongside the number of responses behind each location.")
        st.dataframe(
            locations.rename(columns={
                "responses": "Responses",
                "avg_satisfaction": "Average satisfaction",
                "avg_reliability": "Average reliability",
            }).rename_axis("Campus location").style.format({
                "Responses": "{:,.0f}",
                "Average satisfaction": "{:.2f}",
                "Average reliability": "{:.2f}",
            }, na_rep="Unavailable"),
            width="stretch",
        )
    with correlation_tab:
        st.caption("Values closer to 1 indicate ratings that tend to rise together. Pearson correlations of generated ratings do not establish cause and effect.")
        rating_names = {
            "speed_rating": "Speed",
            "reliability_rating": "Reliability",
            "satisfaction_rating": "Satisfaction",
        }
        relationship_matrix, relationship_counts = correlation_analysis(filtered)
        if relationship_matrix.notna().any().any():
            render_deeper_chart(px.imshow(
                relationship_matrix.rename(index=rating_names, columns=rating_names),
                text_auto=".2f", aspect="auto", zmin=-1, zmax=1,
                color_continuous_scale=["#030311", "#7371fc", "#e0dffe"],
                labels={"color": "Pearson r"},
            ).update_traces(textfont=dict(color="#ffffff", shadow="auto")), key="rating_relationships_heatmap")
        else:
            st.info("At least three paired ratings with variation are needed to show relationships.")
        st.caption("Lighter cells show stronger positive relationships. Blank cells cannot be estimated; relationships do not prove causation.")
        with st.expander("Sample sizes for rating pairs"):
            st.dataframe(relationship_counts.rename(index=rating_names, columns=rating_names), width="stretch")
    with device_tab:
        st.caption("See average satisfaction for each device, with the number of available ratings to give it context.")
        device_plot = devices.reset_index().dropna(subset=["mean"])
        if device_plot.empty:
            st.info("No valid satisfaction ratings are available for this selection.")
        else:
            render_deeper_chart(px.bar(
                device_plot, x="mean", y="device_type", color="device_type", orientation="h",
                color_discrete_map={"Laptop": "#e0dffe", "Phone": "#7371fc", "Tablet": "#151452"},
                text="mean", custom_data=["count"], range_x=[0, 5],
                labels={"mean": "Average satisfaction", "device_type": ""},
            ).update_traces(
                texttemplate="%{text:.2f} / 5 | n=%{customdata[0]}",
                textposition="auto", textfont=dict(color="#ffffff", shadow="auto"),
            ).update_layout(showlegend=False), key="device_satisfaction_comparison")
        st.caption("Longer bars mean higher average satisfaction in this generated sample. Counts show how many ratings support each bar.")
        with st.expander("Device rating counts"):
            st.dataframe(devices.rename(columns={"mean": "Average satisfaction", "count": "Ratings"})
                         .rename_axis("Device type"), width="stretch")
    with issue_tab:
        known_frequencies = filtered["issue_frequency"].dropna()
        frequent_count = int(known_frequencies.isin(["Often", "Always"]).sum())
        st.metric("Frequent connection issues", "Unavailable" if known_frequencies.empty else f"{frequent_issues:.1f}%")
        st.caption(f"{frequent_count:,} of {len(known_frequencies):,} responses with a known issue frequency report problems Often or Always.")
        if issues.empty:
            st.info("No issue types are available for this selection.")
        else:
            issue_shares = issues.rename_axis("location").reset_index().melt(
                id_vars="location", var_name="issue_type", value_name="percentage"
            )
            render_chart(
                px.bar(
                    issue_shares, x="location", y="percentage", color="issue_type",
                    color_discrete_map={
                        "None": "#e0dffe", "Dropped connection": "#7371fc",
                        "Slow connection": "#9694f9", "Unable to connect": "#313078",
                        "Weak signal": "#F6DE95",
                    },
                    labels={"location": "Campus location", "percentage": "%", "issue_type": "Issue type"},
                    range_y=[0, 100], barmode="stack",
                ).update_layout(
                    legend=dict(title_text="", orientation="h", yanchor="bottom", y=1.02, x=0),
                    margin=dict(t=90),
                ).update_xaxes(title_text=None),
                width="stretch", theme=None,
             key="issue_types_by_location")
            st.caption("Each location totals 100% of responses with a known issue type. None means no issue; blank issue types are excluded.")
        st.caption("Missing ratings are left unfilled. Averages use available ratings; correlation pairs may use different numbers of responses.")

with st.container(border=True, key="deeper-analysis"):
    st.subheader("A deeper look at Wi-Fi experiences")
    st.caption(
        "These analyses use synthetic, generated survey data and your current filters. "
        "Relationships describe this demonstration dataset and do not prove causation."
    )
    st.caption(f"Selected sample: {len(filtered):,} responses. Missing or invalid ratings are never filled in.")
    corr_view, frequency_view, satisfaction_view, regression_view = st.tabs(
        ["Correlation heatmap", "Issue frequency by location", "Satisfaction by device", "Regression analysis"]
    )
    with corr_view:
        matrix, pair_counts = correlation_analysis(filtered)
        names = {"speed_rating": "Speed", "reliability_rating": "Reliability", "satisfaction_rating": "Satisfaction"}
        readable = matrix.rename(index=names, columns=names)
        if matrix.notna().any().any():
            render_deeper_chart(px.imshow(
                readable, text_auto=".2f", aspect="auto", zmin=-1, zmax=1,
                color_continuous_scale=["#030311", "#7371fc", "#e0dffe"],
                labels={"color": "Pearson r"},
            ).update_traces(textfont=dict(color="#ffffff", shadow="auto")), key="deeper_correlation_heatmap")
        else:
            st.info("There are too few paired ratings or no variation to show correlations. Each pair needs at least three valid responses.")
        st.caption("Near +1 means ratings tend to rise together; near -1 means they move in opposite directions. Near zero means little straight-line relationship. Blank cells cannot be estimated.")
        st.dataframe(pair_counts.rename(index=names, columns=names), width="stretch")
        st.caption("The table shows valid paired ratings for each cell. Ratings are ordinal, so Pearson correlation is a descriptive approximation.")
        pair = matrix.loc[["speed_rating", "reliability_rating"], "satisfaction_rating"].dropna()
        if not pair.empty:
            strongest = pair.abs().idxmax()
            st.caption(f"In this selection, {names[strongest].lower()} has the stronger available link with satisfaction: r = {pair[strongest]:.2f}, based on {pair_counts.loc[strongest, 'satisfaction_rating']:,} paired ratings. This is an association, not a cause.")
    with frequency_view:
        frequencies = issue_frequency_by_location(filtered)
        usable = frequencies.loc[frequencies["n"].gt(0)]
        if usable.empty:
            st.info("No recognized issue frequencies are available for this selection.")
        else:
            render_deeper_chart(px.bar(
                usable, x="location", y="percentage", color="frequency", barmode="stack",
                category_orders={"frequency": FREQUENCIES},
                color_discrete_map=dict(zip(FREQUENCIES, ["#e0dffe", "#9694f9", "#7371fc", "#313078", "#F6DE95"])),
                range_y=[0, 100], labels={"location": "", "percentage": "%", "frequency": ""},
            ), key="location_issue_frequency")
            frequent_by_location = usable.loc[usable["frequency"].isin(["Often", "Always"])].groupby("location")["percentage"].sum()
            leader = frequent_by_location.idxmax()
            st.caption(f"{leader} has the highest share of Often or Always responses in this selection: {frequent_by_location[leader]:.1f}%. Small groups can shift this comparison considerably.")
        st.dataframe(frequencies[["location", "n", "excluded"]].drop_duplicates().rename(
            columns={"location": "Location", "n": "Known frequencies", "excluded": "Missing or unrecognized"}
        ), hide_index=True, width="stretch")
        st.caption("Each bar totals 100% of known frequency responses at that location. Missing or unrecognized frequencies are excluded from the denominator.")
    with satisfaction_view:
        device_summary = satisfaction_by_device(filtered)
        usable_devices = device_summary.loc[device_summary["n"].gt(0)]
        if usable_devices.empty:
            st.info("No valid satisfaction ratings are available by device.")
        else:
            render_deeper_chart(px.bar(
                usable_devices, x="device_type", y="mean", color="device_type", text="n",
                color_discrete_map={"Laptop": "#e0dffe", "Phone": "#7371fc", "Tablet": "#151452"},
                range_y=[0, 5], labels={"device_type": "", "mean": "Average satisfaction"},
            ).update_traces(texttemplate="n=%{text}", textposition="outside", cliponaxis=False,
                            textfont_color="#ffffff"), key="deeper_device_satisfaction")
            best = usable_devices.loc[usable_devices["mean"].idxmax()]
            st.caption(f"{best['device_type']} has the highest average here: {best['mean']:.2f} out of 5, from {int(best['n']):,} ratings. Device groups differ in size, so this does not show that the device caused the rating.")
        st.dataframe(device_summary.rename(columns={"device_type": "Device", "responses": "Responses", "n": "Valid ratings", "mean": "Average satisfaction"}), hide_index=True, width="stretch")
    with regression_view:
        model = regression_analysis(filtered)
        st.caption(f"Model sample: {model['n']:,} complete responses; {model['excluded']:,} excluded for missing or invalid ratings.")
        if not model["ok"]:
            st.info(model["reason"])
        else:
            coefficients = model["coefficients"]
            st.metric("In-sample R squared", f"{model['r_squared']:.3f}")
            st.dataframe(coefficients.rename("Coefficient").to_frame(), width="stretch")
            render_deeper_chart(px.scatter(
                model["fitted"], x="satisfaction_rating", y="fitted_satisfaction",
                color_discrete_sequence=["#9694f9"], opacity=0.35,
                labels={"satisfaction_rating": "Recorded satisfaction", "fitted_satisfaction": "Fitted satisfaction"},
            ).add_shape(type="line", x0=1, x1=5, y0=1, y1=5,
                        line=dict(color="#F6DE95", dash="dash")), key="regression_fitted_satisfaction")
            for predictor in ["Speed", "Reliability"]:
                value = coefficients[predictor]
                direction = "higher" if value >= 0 else "lower"
                st.caption(f"A one-point increase in {predictor.lower()} is associated with {abs(value):.2f} points {direction} fitted satisfaction, holding the other rating constant.")
            st.caption("The yellow diagonal marks a perfect match between recorded and fitted ratings. R squared describes fit on these same responses, not performance on new data. Overlapping points may hide repeated responses.")
        st.caption("This is descriptive linear regression on ordinal ratings. No causal effect or statistical significance is claimed; predictions may fall outside the rating scale. Correlated predictors can make coefficients unstable, especially in small selections.")


with st.container(border=True, key="student-comments"):
    st.markdown(
        '<div class="dashboard-hero comments-hero"><h2>Student comments by campus location</h2></div>',
        unsafe_allow_html=True,
    )
    st.caption(
        "Find the three comments that come up most often at your chosen location. "
        "Each percentage shows its share of the comments in your current selection."
    )
    comment_location = st.selectbox(
        "Comment location",
        options=sorted(filtered["location"].dropna().unique().tolist()),
        key="comment_location",
    )
    comment_rows = filtered.loc[filtered["location"].eq(comment_location)]
    comment_text = comment_rows["comments"].astype("string").fillna("").str.strip()
    comments = comment_rows.loc[comment_text.ne(""), ["location"]].copy()
    comments["comment"] = comment_text.loc[comments.index]
    st.caption(f"{len(comments):,} comments for this selection.")
    if comments.empty:
        st.info("No comments are available for the selected filters.")
    else:
        for location, location_comments in comments.groupby("location", sort=True):
            counts = location_comments["comment"].value_counts()
            top_comments = sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:3]
            with st.container(border=True):
                st.markdown(
                    f'<span class="comment-location-bubble">{escape(str(location))}</span>',
                    unsafe_allow_html=True,
                )
                for comment, count in top_comments:
                    st.text(comment)
                    st.caption(
                        f"{count:,} of {len(location_comments):,} comments "
                        f"- {count / len(location_comments):.1%}."
                    )

with st.expander("Preview survey fields"):
    st.dataframe(
        filtered.drop(columns=["comments"], errors="ignore"),
        width="stretch",
        hide_index=True,
    )

st.markdown(
    '<p style="color: #ffffff; font-size: 0.85rem;">'
    'For data privacy reasons, this dashboard uses generated survey data for demonstration only. '
    'It does not represent actual student reports or measured campus Wi-Fi performance '
    'and cannot establish causation.</p>',
    unsafe_allow_html=True,
)
