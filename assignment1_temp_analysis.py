import os
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Dict

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import pandas as pd
import seaborn as sns

# --- CONFIGURATION ---
DATA_DIR = "data"
PLOTS_DIR = "plots"
OUTPUTS_DIR = "outputs"

# Set visual style for plots
sns.set_theme(style="whitegrid", context="notebook")

os.makedirs(PLOTS_DIR, exist_ok=True)
os.makedirs(OUTPUTS_DIR, exist_ok=True)

STATE_CONFIG = {
    "Washington": {"file": "washington.csv", "temp_col": "temperature"},
    "Massachusetts": {"file": "massachusetts.csv", "temp_col": "temperature"},
    "Texas": {"file": "texas.csv", "temp_col": "temperature"},
    "Illinois": {"file": "illinois.csv", "temp_col": "temperature"},
    "Wisconsin": {"file": "wisconsin.csv", "temp_col": "temperature"},
}


# --- HELPERS ---
def get_season(month):
    if month in (12, 1, 2):
        return "Winter"
    elif month in (3, 4, 5):
        return "Spring"
    elif month in (6, 7, 8):
        return "Summer"
    else:
        return "Fall"

def safe_markdown(df):
    """Safely converts DF to markdown, falling back to string if tabulate is missing."""
    try:
        return df.to_markdown()
    except ImportError:
        return df.to_string()
    except Exception:
        return df.to_string()

def load_and_clean_state(state_name, filepath, temp_col):
    full_path = os.path.join(DATA_DIR, filepath)
    if not os.path.exists(full_path):
        raise FileNotFoundError(f"{full_path} not found")
    
    df = pd.read_csv(full_path)
    if "date" not in df.columns or temp_col not in df.columns:
        raise KeyError("Missing required columns")
        
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date")
    df = df[["date", temp_col]].copy()
    df.rename(columns={temp_col: "temperature"}, inplace=True)
    df["temperature"] = df["temperature"].interpolate(limit_direction="both")
    
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["season"] = df["month"].apply(get_season)
    df["state"] = state_name
    return df


def compute_descriptive_stats(df):
    mode_val = df["temperature"].round(0).mode()
    mode_val = mode_val.iloc[0] if not mode_val.empty else np.nan
    return {
        "mean": df["temperature"].mean(),
        "median": df["temperature"].median(),
        "mode": mode_val,
        "max": df["temperature"].max(),
        "min": df["temperature"].min(),
        "std": df["temperature"].std(),
    }


def seasonal_stats(df):
    stats = df.groupby("season")["temperature"].agg(
        ["mean", "median", "max", "min", "std", "count"]
    )
    return stats.reindex(["Winter", "Spring", "Summer", "Fall"])


# --- PLOTTING ---
def plot_histogram(df, state_name):
    plt.figure(figsize=(10, 6))
    sns.histplot(df["temperature"], bins=40, kde=True, color="skyblue")
    plt.title(f"Temperature Distribution: {state_name}")
    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, f"{state_name}_histogram.png"))
    plt.close()


def plot_seasonal_boxplot(df, state_name):
    plt.figure(figsize=(10, 6))
    sns.boxplot(data=df, x="season", y="temperature", hue="season", legend=False,
                order=["Winter", "Spring", "Summer", "Fall"], palette="coolwarm")
    plt.title(f"Seasonal Variability: {state_name}")
    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, f"{state_name}_seasonal_boxplot.png"))
    plt.close()


def create_trend_figure(states_data):
    """Creates and returns the matplotlib Figure for embedding."""
    fig = plt.Figure(figsize=(10, 5), dpi=100)
    ax = fig.add_subplot(111)
    
    for state_name, df in states_data.items():
        df_sorted = df.sort_values("date")
        # 30-day rolling average for smoothness
        rolling = df_sorted["temperature"].rolling(window=30).mean()
        ax.plot(df_sorted["date"], rolling, label=state_name, linewidth=1.5, alpha=0.8)
        
    ax.set_title("30-Day Moving Average Temperature (Trend)")
    ax.set_xlabel("Year")
    ax.set_ylabel("Temperature (°C)")
    ax.legend()
    ax.grid(True, linestyle='--', alpha=0.7)
    return fig


def plot_correlation_heatmap_monthly(corr):
    plt.figure(figsize=(12, 3))
    sns.heatmap(corr.to_frame().T, annot=True, cmap="RdBu_r", vmin=-1, vmax=1, fmt=".2f")
    plt.title("Monthly Correlation: WA vs MA")
    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "WA_MA_monthly_correlation_heatmap.png"))
    plt.close()


def plot_correlation_heatmap_seasonal(corr):
    plt.figure(figsize=(8, 3))
    sns.heatmap(corr.to_frame().T, annot=True, cmap="RdBu_r", vmin=-1, vmax=1, fmt=".2f")
    plt.title("Seasonal Correlation: WA vs MA")
    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, "WA_MA_seasonal_correlation_heatmap.png"))
    plt.close()


# --- ANALYSIS ---
def monthly_correlation(wa, ma):
    merged = pd.merge(wa, ma, on="date", suffixes=("_WA", "_MA"))
    merged["month"] = merged["date"].dt.month
    
    def corr_func(g):
        return g["temperature_WA"].corr(g["temperature_MA"])

    corr = merged.groupby("month").apply(corr_func, include_groups=False)
    corr.index = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", 
                  "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    return corr


def seasonal_correlation(wa, ma):
    merged = pd.merge(wa, ma, on="date", suffixes=("_WA", "_MA"))
    merged["month"] = merged["date"].dt.month
    merged["season"] = merged["month"].apply(get_season)

    def corr_func(g):
        return g["temperature_WA"].corr(g["temperature_MA"])

    corr = merged.groupby("season").apply(corr_func, include_groups=False)
    return corr.reindex(["Winter", "Spring", "Summer", "Fall"])


# --- REPORTING ---
def generate_dynamic_insights(overall_df):
    hottest = overall_df['mean'].idxmax()
    coldest = overall_df['mean'].idxmin()
    volatile = overall_df['std'].idxmax()
    return (
        f"• Hottest State: {hottest} ({overall_df.loc[hottest, 'mean']:.1f}°C)\n"
        f"• Coldest State: {coldest} ({overall_df.loc[coldest, 'mean']:.1f}°C)\n"
        f"• Most Volatile: {volatile} (StdDev: {overall_df.loc[volatile, 'std']:.1f})"
    )

def generate_markdown_report(overall, seasonal, monthly, seasonal_c, insights_text):
    path = os.path.join(OUTPUTS_DIR, "report.md")
    high_corr = monthly[monthly >= 0.7]
    
    with open(path, "w") as f:
        f.write("# U.S. Temperature Analysis Report\n\n")
        f.write("## 1. Executive Summary\n")
        f.write(insights_text + "\n")
        
        f.write("\n## 2. Descriptive Statistics\n")
        f.write(safe_markdown(overall))
        
        f.write("\n\n## 3. Correlation (WA vs MA)\n")
        f.write("### Monthly\n")
        f.write(safe_markdown(monthly.to_frame(name="Correlation")))
        
        f.write("\n\n## 4. Key Findings\n")
        if not high_corr.empty:
            f.write(f"- High Correlation Months: {', '.join(high_corr.index)}\n")
        else:
            f.write("- High Correlation Months: None\n")
            
    return path


# --- NEW MODERN UI ---
class DashboardApp:
    def __init__(self, root, overall_df, monthly_corr, trend_fig, insights, report_path):
        self.root = root
        self.root.title("Climate Analytics Dashboard")
        self.root.geometry("1100x750")
        
        # Apply a clean theme and configure fonts
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure Table Headings and Rows Fonts
        style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"))
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=28)
        
        # Title
        title_frame = tk.Frame(root, bg="#2c3e50", pady=15)
        title_frame.pack(fill=tk.X)
        tk.Label(title_frame, text="U.S. Temperature Analysis Dashboard", 
                 font=("Segoe UI", 20, "bold"), bg="#2c3e50", fg="white").pack()

        # Tabs
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Tab 1: Executive Summary
        self.tab_summary = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_summary, text="   Executive Summary   ")
        self.build_summary_tab(insights, report_path)

        # Tab 2: Data Tables
        self.tab_data = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_data, text="   Data & Statistics   ")
        self.build_data_tab(overall_df)

        # Tab 3: Visualizations
        self.tab_viz = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_viz, text="   Visualizations   ")
        self.build_viz_tab(trend_fig)

    def build_summary_tab(self, insights, report_path):
        # Main container with white background
        frame = tk.Frame(self.tab_summary, bg="white", padx=40, pady=40)
        frame.pack(fill=tk.BOTH, expand=True)

        # 1. Key Insights Section
        # CENTERED HEADER
        tk.Label(frame, text="Key Insights", font=("Segoe UI", 18, "bold"), 
                 bg="white", fg="#2980b9", justify=tk.CENTER).pack(pady=(0, 15))
        
        # CENTERED CONTENT BOX
        insight_lbl = tk.Label(frame, text=insights, font=("Segoe UI", 14), 
                               justify=tk.CENTER, bg="#f4f6f7", padx=30, pady=20, relief="flat")
        insight_lbl.pack(fill=tk.X, pady=(0, 40))

        # 2. Report Status Section
        # CENTERED HEADER
        tk.Label(frame, text="Report Status", font=("Segoe UI", 16, "bold"), 
                 bg="white", fg="#27ae60", justify=tk.CENTER).pack(pady=(0, 10))
        
        # CENTERED PATH TEXT
        report_lbl = tk.Label(frame, text=f"Full report generated successfully at:\n{os.path.abspath(report_path)}", 
                 font=("Consolas", 11), bg="white", justify=tk.CENTER, fg="#555")
        report_lbl.pack(pady=(0, 20))

        # Close Button
        btn = ttk.Button(frame, text="Close Dashboard", command=self.root.destroy)
        btn.pack(side=tk.BOTTOM, pady=0)

    def build_data_tab(self, df):
        # Create Treeview Frame
        tree_frame = ttk.Frame(self.tab_data)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Reset index to treat 'State' as a normal column
        df_reset = df.reset_index()
        df_reset.rename(columns={"state": "State"}, inplace=True)
        
        cols = list(df_reset.columns)

        tree = ttk.Treeview(tree_frame, columns=cols, show="headings", height=15)
        
        # Scrollbars
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        hsb.pack(side=tk.BOTTOM, fill=tk.X)
        tree.pack(fill=tk.BOTH, expand=True)

        # Define headings with center alignment
        for col in cols:
            tree.heading(col, text=col.title(), anchor="center")
            tree.column(col, width=120, anchor="center")
        
        # Insert Data
        for _, row in df_reset.iterrows():
            formatted_row = []
            for c in cols:
                val = row[c]
                if isinstance(val, (int, float)):
                    formatted_row.append(f"{val:.2f}")
                else:
                    formatted_row.append(str(val))
            
            tree.insert("", tk.END, values=formatted_row)

    def build_viz_tab(self, fig):
        canvas = FigureCanvasTkAgg(fig, master=self.tab_viz)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=20, pady=20)


# --- MAIN PIPELINE ---
def main():
    states_data = {}
    overall_rows = []
    seasonal_frames = []

    print("Starting Professional Analysis...")
    
    # 1. Process States
    for state, cfg in STATE_CONFIG.items():
        print(f"Processing {state}...")
        df = load_and_clean_state(state, cfg["file"], cfg["temp_col"])
        states_data[state] = df

        stats = compute_descriptive_stats(df)
        stats["state"] = state
        overall_rows.append(stats)

        s_stats = seasonal_stats(df)
        s_stats["state"] = state
        seasonal_frames.append(s_stats)

        plot_histogram(df, state)
        plot_seasonal_boxplot(df, state)

    # 2. Aggregation
    overall_df = pd.DataFrame(overall_rows).set_index("state")
    overall_df.to_csv(os.path.join(OUTPUTS_DIR, "overall_stats.csv"))

    seasonal_all = pd.concat(seasonal_frames, keys=STATE_CONFIG.keys(), names=["state", "season"])
    seasonal_all.to_csv(os.path.join(OUTPUTS_DIR, "seasonal_stats.csv"))
    
    combined = pd.concat([states_data["Washington"], states_data["Massachusetts"], states_data["Texas"]])
    combined.to_csv(os.path.join(OUTPUTS_DIR, "clean_WA_MA_TX.csv"), index=False)

    # 3. Visualization Object (For UI)
    trend_fig = create_trend_figure(states_data)
    # Save a copy to disk too
    trend_fig.savefig(os.path.join(PLOTS_DIR, "all_states_trend.png"))

    # 4. Correlations
    monthly_corr = monthly_correlation(states_data["Washington"], states_data["Massachusetts"])
    seasonal_corr = seasonal_correlation(states_data["Washington"], states_data["Massachusetts"])
    plot_correlation_heatmap_monthly(monthly_corr)
    plot_correlation_heatmap_seasonal(seasonal_corr)

    # 5. Reporting
    insights_text = generate_dynamic_insights(overall_df)
    report_path = generate_markdown_report(overall_df, seasonal_all, monthly_corr, seasonal_corr, insights_text)
    
    print(f"\nAnalysis Complete. Launching Dashboard...")

    # 6. Launch Modern UI
    root = tk.Tk()
    app = DashboardApp(root, overall_df, monthly_corr, trend_fig, insights_text, report_path)
    root.mainloop()

if __name__ == "__main__":
    main()