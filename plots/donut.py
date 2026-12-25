import html

import altair as alt
import pandas as pd

from config.colors import (
    DONUT_CENTER_SUBTITLE_COLOR,
    DONUT_OTHERS_COLOR,
    DONUT_PALETTE,
)
from config.config import (
    DONUT_CORNER_RADIUS,
    DONUT_HEIGHT,
    DONUT_INNER_RADIUS,
    DONUT_LEGEND_COLUMN_PADDING,
    DONUT_LEGEND_COLUMNS,
    DONUT_LEGEND_FONT_SIZE,
    DONUT_LEGEND_ROW_PADDING,
    DONUT_OUTER_RADIUS,
    DONUT_PAD_ANGLE,
    DONUT_PERCENT_DECIMALS,
    DONUT_SHOW_LEGEND_PERCENT,
)
from utils.helper import format_compact_currency


def build_donut_header_html(title: str, subtitle: str) -> str:
    """Returns a live theme-reactive HTML title & subtitle above the donut."""
    esc_title = html.escape(title)
    esc_subtitle = html.escape(subtitle)
    return f"""
        <div style="text-align: center; line-height: 1.25; margin: 2px 0 0 0;">
            <div style="
                font-size: 0.95rem;
                font-weight: 600;
                color: var(--text-color);
            ">{esc_title}</div>
            <div style="
                font-size: 0.72rem;
                color: {DONUT_CENTER_SUBTITLE_COLOR};
                margin-top: 2px;
            ">{esc_subtitle}</div>
        </div>
    """


def build_donut_center_overlay_html(
    breakdown_df: pd.DataFrame,
    center_label: str = "Expenses",
    height: int = DONUT_HEIGHT,
) -> str:
    """Returns a live theme-reactive center total pulled directly over the
    fixed-height Altair donut ring right above it inside a `gap=None` container.

    Uses only its own class (no Streamlit internal `data-testid` selectors),
    `pointer-events: none` so slice hover tooltips pass straight through, and
    `var(--text-color)` so Dark <-> Light switches update instantaneously.
    """
    if breakdown_df.empty:
        return ""
    total_val = float(breakdown_df["amount"].sum())
    esc_total = html.escape(format_compact_currency(total_val))
    esc_label = html.escape(center_label)
    return f"""
        <div style="
            position: relative;
            top: -{height}px;
            height: {height}px;
            margin-bottom: -{height}px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            text-align: center;
            line-height: 1.2;
            pointer-events: none;
            z-index: 2;
        ">
            <div style="
                font-size: 1.25rem;
                font-weight: 700;
                color: var(--text-color);
                white-space: nowrap;
            ">{esc_total}</div>
            <div style="
                font-size: 0.7rem;
                font-weight: 500;
                color: {DONUT_CENTER_SUBTITLE_COLOR};
                margin-top: 2px;
            ">{esc_label}</div>
        </div>
    """


def build_donut_legend_html(
    breakdown_df: pd.DataFrame,
    legend_columns: int = DONUT_LEGEND_COLUMNS,
    show_legend_percent: bool = DONUT_SHOW_LEGEND_PERCENT,
) -> str:
    """Returns a live theme-reactive N-column HTML legend with percentages."""
    if breakdown_df.empty:
        return ""

    chart_df = breakdown_df.copy().sort_values("rank", ascending=True)
    legend_items: list[str] = []
    palette_idx = 0

    for _, row in chart_df.iterrows():
        cat = str(row["category"])
        share = float(row["share"])
        amt_fmt = str(row["amount_fmt"])
        share_fmt = str(row["share_fmt"])

        if cat.lower() == "others":
            color = DONUT_OTHERS_COLOR
        else:
            color = DONUT_PALETTE[palette_idx % len(DONUT_PALETTE)]
            palette_idx += 1

        tip = html.escape(f"{cat}: {amt_fmt} ({share_fmt})")
        if show_legend_percent:
            label_text = f"{cat} ({share * 100:.{DONUT_PERCENT_DECIMALS}f}%)"
        else:
            label_text = cat
        esc_label = html.escape(label_text)

        legend_items.append(
            f'<div class="cb-donut-legend-item" title="{tip}">'
            f'<span class="cb-donut-dot" style="background:{color};"></span>'
            f'<span class="cb-donut-label">{esc_label}</span>'
            f"</div>"
        )

    legend_html = "\n".join(legend_items)
    return f"""
        <style>
            .cb-donut-legend {{
                display: grid;
                grid-template-columns: repeat({legend_columns}, minmax(0, 1fr));
                gap: {DONUT_LEGEND_ROW_PADDING}px {DONUT_LEGEND_COLUMN_PADDING}px;
                margin-top: 2px;
                padding: 0 2px;
                width: 100%;
                box-sizing: border-box;
            }}
            .cb-donut-legend-item {{
                display: flex;
                align-items: center;
                gap: 5px;
                min-width: 0;
                font-size: {DONUT_LEGEND_FONT_SIZE}px;
                line-height: 1.25;
                color: var(--text-color);
                cursor: default;
            }}
            .cb-donut-dot {{
                width: 8px;
                height: 8px;
                border-radius: 50%;
                flex-shrink: 0;
            }}
            .cb-donut-label {{
                overflow: hidden;
                text-overflow: ellipsis;
                white-space: nowrap;
            }}
        </style>
        <div class="cb-donut-legend">
            {legend_html}
        </div>
    """


def create_category_donut_chart(
    breakdown_df: pd.DataFrame,
    height: int = DONUT_HEIGHT,
) -> alt.Chart:
    """Creates a crisp anti-aliased Altair `mark_arc` donut chart starting at
    12 o'clock and proceeding clockwise with full native hover tooltips.

    Legend and center total are intentionally rendered as HTML outside Vega so
    the ring center never shifts and colors react live to Dark <-> Light toggles.
    """
    if breakdown_df.empty:
        empty_df = pd.DataFrame([{"msg": "No transactions"}])
        return (
            alt.Chart(empty_df)
            .mark_text(fontSize=12, color=DONUT_CENTER_SUBTITLE_COLOR)
            .encode(text="msg:N")
            .properties(height=height)
            .configure(padding=0)
            .configure_view(strokeWidth=0)
        )

    chart_df = breakdown_df.copy().sort_values("rank", ascending=True)
    categories = chart_df["category"].tolist()

    colors: list[str] = []
    palette_idx = 0
    for cat in categories:
        if cat.lower() == "others":
            colors.append(DONUT_OTHERS_COLOR)
        else:
            colors.append(DONUT_PALETTE[palette_idx % len(DONUT_PALETTE)])
            palette_idx += 1

    # Vega-Lite theta stacks clockwise starting at 0 radians (12 o'clock).
    return (
        alt.Chart(chart_df)
        .mark_arc(
            innerRadius=DONUT_INNER_RADIUS,
            outerRadius=DONUT_OUTER_RADIUS,
            cornerRadius=DONUT_CORNER_RADIUS,
            padAngle=DONUT_PAD_ANGLE,
            strokeWidth=0,
        )
        .encode(
            theta=alt.Theta("amount:Q", stack=True),
            order=alt.Order("rank:Q", sort="ascending"),
            color=alt.Color(
                "category:N",
                title=None,
                scale=alt.Scale(domain=categories, range=colors),
                legend=None,
            ),
            tooltip=[
                alt.Tooltip("category:N", title="Category"),
                alt.Tooltip("amount_fmt:N", title="Amount"),
                alt.Tooltip("share_fmt:N", title="Share"),
            ],
        )
        .properties(height=height)
        .configure(padding=0)
        .configure_view(strokeWidth=0)
    )
