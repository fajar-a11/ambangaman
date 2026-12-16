"""Visualisasi peta zonasi interaktif TPST Bantargebang dengan indikator warna biner tegas."""

import plotly.graph_objects as go

from src.config import STATUS_LAYAK, ZONES


def build_zoning_map(zone_statuses: dict[str, str], selected_zone_id: str) -> go.Figure:
    fig = go.Figure()

    for zone_id, zone in ZONES.items():
        status = zone_statuses.get(zone_id, zone["default_status"])
        is_selected = zone_id == selected_zone_id

        if status == STATUS_LAYAK:
            fill_color = "rgba(30, 132, 73, 0.80)"
            border_color = "#0B5345"
        elif zone["locked_permanent_closure"]:
            fill_color = "rgba(28, 28, 28, 0.88)"
            border_color = "#922B21"
        else:
            fill_color = "rgba(169, 50, 38, 0.85)"
            border_color = "#1C1C1C"

        line_width = 4 if is_selected else 1.8
        if is_selected:
            border_color = "#F4D03F"

        lock_label = " [TERKUNCI]" if zone["locked_permanent_closure"] else ""
        hover_text = (
            f"<b>{zone['name']}{lock_label}</b><br>"
            f"Kategori: {zone['group']}<br>"
            f"Status: <b>{status}</b><br>"
            f"{zone['description']}"
        )

        fig.add_trace(
            go.Scatter(
                x=zone["polygon_x"],
                y=zone["polygon_y"],
                fill="toself",
                fillcolor=fill_color,
                line=dict(color=border_color, width=line_width),
                mode="lines",
                name=zone["name"],
                hoverinfo="text",
                text=hover_text,
                showlegend=False,
            )
        )

        cx, cy = zone["center"]
        short_status = "LAYAK 24 JAM" if status == STATUS_LAYAK else "TUTUP PERMANEN"
        fig.add_annotation(
            x=cx,
            y=cy,
            text=f"<b>{zone['name']}</b><br><span style='font-size:11px'>{short_status}</span>",
            showarrow=False,
            font=dict(color="white", size=12),
            align="center",
        )

    fig.update_layout(
        title="Peta Zonasi Operasional TPST Bantargebang",
        height=390,
        margin=dict(l=10, r=10, t=42, b=10),
        xaxis=dict(visible=False, range=[0, 11]),
        yaxis=dict(visible=False, range=[0.8, 9.2], scaleanchor="x", scaleratio=0.85),
        plot_bgcolor="#F4F6F7",
        paper_bgcolor="white",
    )
    return fig