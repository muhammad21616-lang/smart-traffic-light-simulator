
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd


def create_queue_chart(results):
    rows = []

    for strategy, data in results.items():
        for second, queues in enumerate(data["queue_history"]):
            for direction, count in queues.items():
                rows.append({
                    "Second": second,
                    "Direction": direction,
                    "Vehicles": count,
                    "Strategy": strategy
                })

    df = pd.DataFrame(rows)

    fig = px.line(
        df,
        x="Second",
        y="Vehicles",
        color="Direction",
        facet_row="Strategy",
        title="Traffic Queue Length Over Time",
        labels={
            "Second": "Simulation Time (seconds)",
            "Vehicles": "Vehicles Waiting"
        }
    )

    fig.update_layout(height=600)
    return fig


def create_comparison_chart(results):
    strategies = list(results.keys())

    fig = go.Figure()

    metrics = [
        ("Average Waiting Time", "average_waiting_time"),
        ("Throughput", "throughput"),
        ("Vehicles Passed", "total_passed")
    ]

    for label, key in metrics:
        fig.add_trace(go.Bar(
            name=label,
            x=strategies,
            y=[results[s][key] for s in strategies]
        ))

    fig.update_layout(
        title="Fixed-Time vs Adaptive Signal Comparison",
        barmode="group",
        xaxis_title="Signal Strategy",
        yaxis_title="Performance Value"
    )

    return fig

