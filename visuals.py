import plotly.graph_objects as go

def intersection_figure(queues, green_axis):
    fig = go.Figure()
    # Road cross layout
    fig.add_shape(type="rect", x0=-1.1, y0=-3, x1=1.1, y1=3, fillcolor="#555", line_color="#555")
    fig.add_shape(type="rect", x0=-3, y0=-1.1, x1=3, y1=1.1, fillcolor="#555", line_color="#555")
    fig.add_shape(type="line", x0=0, y0=-3, x1=0, y1=3, line=dict(color="white", dash="dash", width=2))
    fig.add_shape(type="line", x0=-3, y0=0, x1=3, y1=0, line=dict(color="white", dash="dash", width=2))
    positions = {"North": (0, 2.1), "South": (0, -2.1), "East": (2.1, 0), "West": (-2.1, 0)}
    for direction, (x, y) in positions.items():
        axis = "NS" if direction in ("North", "South") else "EW"
        color = "#22c55e" if axis == green_axis else "#ef4444"
        fig.add_trace(go.Scatter(x=[x], y=[y], mode="markers+text",
            marker=dict(size=30, color=color, line=dict(color="white", width=2)),
            text=[f"{direction}<br>Queue: {queues[direction]}"],
            textposition="middle center", textfont=dict(color="white", size=11),
            name=direction, hovertemplate=f"{direction}: {queues[direction]} vehicles<extra></extra>"))
    fig.update_layout(title="Four-way intersection (green = active axis)", height=430,
                      showlegend=False, margin=dict(l=10,r=10,t=50,b=10),
                      xaxis=dict(visible=False, range=[-3.4,3.4]),
                      yaxis=dict(visible=False, range=[-3.4,3.4], scaleanchor="x"))
    return fig
