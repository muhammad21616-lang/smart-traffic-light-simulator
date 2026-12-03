"""Command-line runner: creates a CSV comparison without launching Streamlit."""
from src.simulator import SimulationConfig, run_comparison
import pandas as pd

if __name__ == "__main__":
    config = SimulationConfig()
    result = run_comparison(config)
    rows = []
    for label, key in [("Fixed-time", "fixed"), ("Adaptive", "adaptive")]:
        rows.append({"Strategy": label, **result[key]["metrics"]})
    df = pd.DataFrame(rows)
    print(df.to_string(index=False))
    df.to_csv("simulation_results.csv", index=False)
    print("\\nSaved simulation_results.csv")
