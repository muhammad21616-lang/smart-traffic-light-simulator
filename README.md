# Smart Traffic Light Simulator

A Python-based four-way intersection simulator that compares fixed-time and adaptive traffic signal strategies.

## Requirements
- Python 3.9 or newer
- Internet connection for the first installation (to install packages)

## Run the project
Open a terminal in this project folder and run:

```bash
python -m venv .venv
```

Activate the environment:

**Windows**
```bash
.venv\Scripts\activate
```

**Linux / Chromebook**
```bash
source .venv/bin/activate
```

Install packages and start the dashboard:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Streamlit will provide a local URL (usually `http://localhost:8501`). Open it in your browser.

## How to use the dashboard
1. Choose simulation duration, vehicle arrival rate, number of lanes, and signal settings in the sidebar.
2. Keep the random seed unchanged to reproduce the same traffic demand.
3. Click **Run simulation**.
4. Compare average waiting time, queue length, maximum queue, vehicles served, and throughput.
5. Download the summary CSV for your report.

## Simulation design
- The intersection has North, South, East, and West approaches.
- Each approach has configurable lanes.
- Vehicle arrivals are generated from a Poisson process.
- Vehicles are stored in FIFO lane queues.
- North/South and East/West are treated as two non-conflicting signal phases.
- Fixed-time control gives both axes a constant green duration.
- Adaptive control estimates the queue on the next axis and adjusts its green duration between the configured minimum and maximum.
- Both strategies use the same pre-generated arrivals for a fair comparison.

## Performance measures
- Average waiting time: mean time from arrival until a vehicle is served.
- Vehicles served: number that passed the intersection during the run.
- Vehicles remaining: vehicles still queued when the simulation ends.
- Average queue length: time-average number of vehicles waiting.
- Maximum queue length: largest observed total queue.
- Throughput: vehicles served per simulation minute.

## Important assumptions / limitations
This is an educational microscopic-style simulation, not a calibrated traffic engineering model. It uses simplified two-phase signal control, no turning movements, no pedestrian crossings, and a probabilistic per-lane discharge model. Results depend on the selected random seed and parameters. Run multiple seeds for a stronger experiment.

## Suggested experiments for the report
1. Low traffic: 4 vehicles/minute/direction.
2. Medium traffic: 10 vehicles/minute/direction.
3. Heavy traffic: 20 vehicles/minute/direction.
4. Repeat each scenario with several random seeds and compare mean waiting time and throughput.

Do not claim adaptive is always better: discuss the results produced by your chosen traffic conditions.

## Animated vehicle view (new)
The dashboard now includes a **Live animated simulator** tab. Press Start / Resume to see cars arrive from four directions, queue behind red lights, and cross the junction on green. Choose Fixed-time or Adaptive from the strategy selector, use Pause to freeze the view, and Reset to start again. The animation refreshes automatically while running.

The animated view is a simplified visual model for demonstration. The Results & comparison tab continues to run the controlled, same-arrivals experiment used for performance statistics.
