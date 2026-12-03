
import streamlit as st
import pandas as pd
import plotly.express as px

from src.simulator import SimulationConfig, run_comparison
from src.live_sim import new_live_state, step_live, queue_counts
from src.animated_view import intersection_animation_figure


st.set_page_config(
    page_title="Smart Traffic Light Simulator",
    page_icon="🚦",
    layout="wide"
)

st.title("🚦 Smart Traffic Light Simulator")
st.caption(
    "Animated four-way intersection with fixed-time and adaptive traffic signal strategies."
)


# SIDEBAR SETTINGS
with st.sidebar:
    st.header("Simulation settings")

    duration = st.slider("Comparison duration (minutes)", 5, 60, 20, 5)
    arrival_rate = st.slider(
        "Vehicle arrival rate (vehicles/minute/direction)", 2, 30, 10
    )
    lanes = st.slider("Lanes per direction", 1, 3, 2)
    fixed_green = st.slider("Fixed green duration (seconds)", 10, 90, 30, 5)
    min_green = st.slider("Adaptive minimum green (seconds)", 10, 40, 15, 5)
    max_green = st.slider("Adaptive maximum green (seconds)", 20, 100, 60, 5)
    seed = st.number_input(
        "Random seed", min_value=0, max_value=999999, value=42, step=1
    )


# SESSION STATE
if "live_state" not in st.session_state:
    st.session_state.live_state = new_live_state(int(seed), lanes)

if "live_running" not in st.session_state:
    st.session_state.live_running = False

if "live_strategy" not in st.session_state:
    st.session_state.live_strategy = "adaptive"


live_tab, results_tab = st.tabs(
    ["🎮 Live animated simulator", "📊 Results & comparison"]
)


# LIVE SIMULATOR
with live_tab:

    st.subheader("Watch vehicles move through the intersection")

    st.write(
        "Cars arrive from all four directions, queue behind the stop lines, "
        "wait at red lights and cross when their signal turns green."
    )

    controls = st.columns([1.2, 1.2, 1.5, 2])

    if controls[0].button(
        "▶ Start / Resume", type="primary", use_container_width=True
    ):
        st.session_state.live_running = True

    if controls[1].button("⏸ Pause", use_container_width=True):
        st.session_state.live_running = False

    if controls[2].button("↻ Reset", use_container_width=True):
        st.session_state.live_running = False
        st.session_state.live_state = new_live_state(int(seed), lanes)

    strategy_label = controls[3].selectbox(
        "Signal strategy",
        ["Adaptive", "Fixed-time"],
        index=0 if st.session_state.live_strategy == "adaptive" else 1
    )

    selected_strategy = (
        "adaptive" if strategy_label == "Adaptive" else "fixed"
    )

    if selected_strategy != st.session_state.live_strategy:
        st.session_state.live_strategy = selected_strategy
        st.session_state.live_state = new_live_state(int(seed), lanes)

    # Only run the fragment automatically while the simulator is running.
    @st.fragment(
        run_every=0.5 if st.session_state.live_running else None
    )
    def render_live_simulator():

        if st.session_state.live_running:
            step_live(
                st.session_state.live_state,
                arrival_rate,
                st.session_state.live_strategy,
                fixed_green,
                min_green,
                max(max_green, min_green)
            )

        figure, counts = intersection_animation_figure(
            st.session_state.live_state
        )

        st.plotly_chart(
            figure,
            use_container_width=True,
            key="live_intersection_plot"
        )

        state = st.session_state.live_state

        stats = st.columns(5)

        stats[0].metric("Simulation time", f"{state['tick']} sec")
        stats[1].metric("Vehicles arrived", state["arrived"])
        stats[2].metric("Vehicles crossed", state["served"])
        stats[3].metric("Vehicles waiting", sum(counts.values()))
        stats[4].metric("Current green", state["axis"])

        st.caption(
            "Vehicle colors distinguish their incoming direction. "
            "Green signal markers show the active road axis. "
            "Press Pause to freeze the animation."
        )

        with st.expander("Live queue by direction"):
            st.dataframe(
                pd.DataFrame([
                    {
                        "Direction": d,
                        "Vehicles in queue": counts[d]
                    }
                    for d in ["North", "East", "South", "West"]
                ]),
                use_container_width=True,
                hide_index=True
            )

    render_live_simulator()


# RESULTS AND COMPARISON
with results_tab:

    st.info(
        "Both strategies receive the same generated vehicle arrival schedule, "
        "making this comparison fair."
    )

    if (
        st.button(
            "▶ Run fixed-time vs adaptive comparison",
            type="primary"
        )
        or "comparison" not in st.session_state
    ):

        cfg = SimulationConfig(
            duration_minutes=duration,
            arrival_rate=arrival_rate,
            lanes_per_direction=lanes,
            fixed_green_seconds=fixed_green,
            min_green_seconds=min_green,
            max_green_seconds=max(max_green, min_green),
            seed=int(seed)
        )

        with st.spinner("Running both traffic strategies..."):
            st.session_state.comparison = run_comparison(cfg)
            st.session_state.config = cfg

    comparison = st.session_state.comparison

    fixed = comparison["fixed"]
    adaptive = comparison["adaptive"]

    summary = pd.DataFrame([
        fixed["metrics"],
        adaptive["metrics"]
    ])

    summary.insert(0, "Strategy", ["Fixed-time", "Adaptive"])

    st.subheader("Performance overview")

    cols = st.columns(4)

    metrics = [
        ("Average waiting time", "avg_wait_seconds", " sec"),
        ("Vehicles served", "vehicles_served", ""),
        ("Average queue length", "avg_queue_length", ""),
        ("Maximum queue", "max_queue_length", "")
    ]

    for col, (label, key, suffix) in zip(cols, metrics):

        fval = fixed["metrics"][key]
        aval = adaptive["metrics"][key]

        better = aval < fval if key != "vehicles_served" else aval > fval

        col.metric(
            label,
            f"{aval:.1f}{suffix}",
            delta=f"{aval-fval:+.1f} vs fixed",
            delta_color="normal" if better else "inverse"
        )

    st.subheader("Strategy comparison")

    display = summary.copy()

    display["avg_wait_seconds"] = display["avg_wait_seconds"].round(2)
    display["avg_queue_length"] = display["avg_queue_length"].round(2)
    display["max_queue_length"] = (
        display["max_queue_length"].round(0).astype(int)
    )

    st.dataframe(
        display,
        use_container_width=True,
        hide_index=True
    )

    c1, c2 = st.columns(2)

    with c1:
        qdf = comparison["queue_history"]

        fig = px.line(
            qdf,
            x="time_minutes",
            y="queue_length",
            color="strategy",
            title="Total queue length over time",
            labels={
                "time_minutes": "Time (minutes)",
                "queue_length": "Queued vehicles"
            }
        )

        st.plotly_chart(fig, use_container_width=True)

    with c2:
        wdf = comparison["wait_history"]

        fig = px.bar(
            wdf,
            x="strategy",
            y="avg_wait_seconds",
            color="strategy",
            title="Average waiting time",
            labels={"avg_wait_seconds": "Seconds"}
        )

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Vehicles arrived vs. served")

    st.plotly_chart(
        px.bar(
            summary,
            x="Strategy",
            y=["vehicles_arrived", "vehicles_served"],
            barmode="group",
            title="Traffic throughput comparison"
        ),
        use_container_width=True
    )

    winner = (
        "Adaptive"
        if adaptive["metrics"]["avg_wait_seconds"]
        < fixed["metrics"]["avg_wait_seconds"]
        else "Fixed-time"
    )

    improvement = 0

    if fixed["metrics"]["avg_wait_seconds"] > 0:
        improvement = (
            (
                fixed["metrics"]["avg_wait_seconds"]
                - adaptive["metrics"]["avg_wait_seconds"]
            )
            / fixed["metrics"]["avg_wait_seconds"]
        ) * 100

    st.success(
        f"Lower average waiting time in this run: **{winner}**. "
        f"Adaptive waiting-time change relative to fixed-time: "
        f"**{improvement:.1f}%**."
    )

    st.download_button(
        "⬇ Download comparison results (CSV)",
        summary.to_csv(index=False).encode("utf-8"),
        file_name="traffic_simulation_summary.csv",
        mime="text/csv"
    )


# HOW IT WORKS
with st.expander("How the strategies work"):

    st.markdown("""
    - **Fixed-time:** North/South and East/West each receive a constant green interval, regardless of queue size.
    - **Adaptive:** The controller checks the queue sizes at phase changes and allocates green time based on traffic demand, within minimum and maximum limits.
    - **Fair comparison:** The analysis engine uses the same pre-generated arrivals for both strategies.
    - **Live animation:** Vehicles are animated on a four-way, multi-lane road. They stop at red signals and move through the intersection on green.
    - **Educational model:** This is a simplified simulation; it does not model turning movements, pedestrians, or calibrated real-world driving behavior.
    """)
