import plotly.graph_objects as go
from src.live_sim import DIRECTIONS, AXIS, queue_counts


def intersection_animation_figure(state):
    fig = go.Figure()
    road = "#3f4650"
    lane_line = "#e8e8e8"
    # Road surface and central junction.
    fig.add_shape(type="rect", x0=-14, y0=-55, x1=14, y1=55, fillcolor=road, line=dict(color=road))
    fig.add_shape(type="rect", x0=-55, y0=-14, x1=55, y1=14, fillcolor=road, line=dict(color=road))
    # Dashed lane separators.
    for x in [-4.7, 4.7]:
        fig.add_shape(type="line", x0=x, y0=-55, x1=x, y1=55, line=dict(color=lane_line, width=1, dash="dash"))
    for y in [-4.7, 4.7]:
        fig.add_shape(type="line", x0=-55, y0=y, x1=55, y1=y, line=dict(color=lane_line, width=1, dash="dash"))
    # Stop lines.
    for coords in [(-14, 14, 14, 14), (-14, -14, 14, -14), (14, -14, 14, 14), (-14, -14, -14, 14)]:
        x0, y0, x1, y1 = coords
        fig.add_shape(type="line", x0=x0, y0=y0, x1=x1, y1=y1, line=dict(color="white", width=3))

    positions = {"North": [], "South": [], "East": [], "West": []}
    for direction in DIRECTIONS:
        for lane_idx, lane in enumerate(state["cars"][direction]):
            offset = (lane_idx - (state["lanes"] - 1) / 2) * 6.0
            for car in lane:
                p = car["progress"]
                if direction == "North": x, y = -offset, 55 - p
                elif direction == "South": x, y = offset, -55 + p
                elif direction == "East": x, y = 55 - p, offset
                else: x, y = -55 + p, -offset
                positions[direction].append((x, y, car["id"]))

    car_colors = {"North": "#60a5fa", "South": "#fbbf24", "East": "#a78bfa", "West": "#fb7185"}
    for direction, points in positions.items():
        if points:
            xs, ys, ids = zip(*points)
            fig.add_trace(go.Scatter(
                x=list(xs), y=list(ys), mode="markers",
                marker=dict(size=13, color=car_colors[direction], symbol="square", line=dict(color="white", width=1)),
                name=f"{direction} vehicles", text=[f"Vehicle {i}" for i in ids],
                hovertemplate="%{text}<extra>" + direction + "</extra>"
            ))

    # Signal indicators: green on active axis, red on inactive axis.
    signal_locs = {"North": (19, 22), "South": (-19, -22), "East": (22, -19), "West": (-22, 19)}
    for direction, (x, y) in signal_locs.items():
        color = "#22c55e" if AXIS[direction] == state["axis"] else "#ef4444"
        fig.add_trace(go.Scatter(x=[x], y=[y], mode="markers+text",
            marker=dict(size=17, color=color, line=dict(color="white", width=1)),
            text=[direction], textposition="top center", textfont=dict(color="white", size=10),
            showlegend=False, hovertemplate=f"{direction}: {'GREEN' if color == '#22c55e' else 'RED'}<extra></extra>"))

    counts = queue_counts(state)
    fig.update_layout(
        title=f"Live intersection · {state['axis']} axis GREEN · simulation time {state['tick']} sec",
        height=560, margin=dict(l=5, r=5, t=55, b=5),
        paper_bgcolor="#111827", plot_bgcolor="#111827", font=dict(color="white"),
        xaxis=dict(range=[-60, 60], visible=False, scaleanchor="y"),
        yaxis=dict(range=[-60, 60], visible=False),
        legend=dict(orientation="h", y=-0.03),
        annotations=[dict(x=0, y=0, text="INTERSECTION", showarrow=False,
                          font=dict(color="#cbd5e1", size=10))]
    )
    return fig, counts
