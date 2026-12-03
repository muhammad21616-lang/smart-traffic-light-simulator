
import plotly.graph_objects as go
from src.live_sim import DIRECTIONS, AXIS, queue_counts


def intersection_animation_figure(state):
    fig = go.Figure()

    road = "#3f4650"
    lane_line = "#d1d5db"

    # Road surfaces
   fig.add_shape(
    type="rect",
    x0=-14, y0=-55, x1=14, y1=55,
    fillcolor=road,
    line=dict(color=road),
    layer="below"
)
   fig.add_shape(
    type="rect",
    x0=-55, y0=-14, x1=55, y1=14,
    fillcolor=road,
    line=dict(color=road),
    layer="below"
)

    # Lane separators
    for x in [-4.7, 4.7]:
        fig.add_shape(
            type="line",
            x0=x, y0=-55, x1=x, y1=55,
            line=dict(color=lane_line, width=1.5, dash="dash")
        )

    for y in [-4.7, 4.7]:
        fig.add_shape(
            type="line",
            x0=-55, y0=y, x1=55, y1=y,
            line=dict(color=lane_line, width=1.5, dash="dash")
        )

    # Stop lines
    stop_lines = [
        (-14, 14, 14, 14),
        (-14, -14, 14, -14),
        (14, -14, 14, 14),
        (-14, -14, -14, 14)
    ]

    for x0, y0, x1, y1 in stop_lines:
        fig.add_shape(
            type="line",
            x0=x0, y0=y0, x1=x1, y1=y1,
            line=dict(color="white", width=3)
        )

    # Vehicle positions
    positions = {
        "North": [],
        "South": [],
        "East": [],
        "West": []
    }

    for direction in DIRECTIONS:
        for lane_idx, lane in enumerate(state["cars"][direction]):
            offset = (
                lane_idx - (state["lanes"] - 1) / 2
            ) * 6.0

            for car in lane:
                p = car["progress"]

                if direction == "North":
                    x, y = -offset, 55 - p
                elif direction == "South":
                    x, y = offset, -55 + p
                elif direction == "East":
                    x, y = 55 - p, offset
                else:
                    x, y = -55 + p, -offset

                positions[direction].append(
                    (x, y, car["id"])
                )

    # Bright vehicle colours
    car_colors = {
        "North": "#38bdf8",
        "South": "#facc15",
        "East": "#c084fc",
        "West": "#fb7185"
    }

    # Draw vehicles
    for direction, points in positions.items():
        if points:
            xs, ys, ids = zip(*points)

            fig.add_trace(
                go.Scatter(
                    x=list(xs),
                    y=list(ys),
                    mode="markers",

                    marker=dict(
                        size=26,
                        color=car_colors[direction],
                        symbol="square",
                        opacity=1,
                        line=dict(
                            color="white",
                            width=2.5
                        )
                    ),

                    name=f"{direction} vehicles",

                    text=[
                        f"Vehicle {vehicle_id}"
                        for vehicle_id in ids
                    ],

                    hovertemplate=(
                        "%{text}<extra>"
                        + direction
                        + "</extra>"
                    )
                )
            )

    # Traffic signal indicators
    signal_locs = {
        "North": (19, 22),
        "South": (-19, -22),
        "East": (22, -19),
        "West": (-22, 19)
    }

    for direction, (x, y) in signal_locs.items():

        is_green = AXIS[direction] == state["axis"]

        color = "#22c55e" if is_green else "#ef4444"

        fig.add_trace(
            go.Scatter(
                x=[x],
                y=[y],
                mode="markers+text",

                marker=dict(
                    size=20,
                    color=color,
                    opacity=1,
                    line=dict(
                        color="white",
                        width=1.5
                    )
                ),

                text=[direction],
                textposition="top center",

                textfont=dict(
                    color="white",
                    size=11
                ),

                showlegend=False,

                hovertemplate=(
                    f"{direction}: "
                    f"{'GREEN' if is_green else 'RED'}"
                    "<extra></extra>"
                )
            )
        )

    # Queue information
    counts = queue_counts(state)

    # Stable chart layout
    fig.update_layout(
        title=(
            f"Live Intersection · "
            f"{state['axis']} Axis GREEN · "
            f"Simulation Time {state['tick']} sec"
        ),

        height=560,

        margin=dict(
            l=5, r=5, t=55, b=5
        ),

        paper_bgcolor="#111827",
        plot_bgcolor="#111827",

        font=dict(color="white"),

        xaxis=dict(
            range=[-60, 60],
            visible=False,
            scaleanchor="y"
        ),

        yaxis=dict(
            range=[-60, 60],
            visible=False
        ),

        legend=dict(
            orientation="h",
            y=-0.03
        ),

        annotations=[
            dict(
                x=0,
                y=0,
                text="INTERSECTION",
                showarrow=False,
                font=dict(
                    color="#cbd5e1",
                    size=10
                )
            )
        ],

        uirevision="traffic-intersection"
    )

    return fig, counts
