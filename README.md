# 🌤️ U.S. Temperature Analysis Dashboard

A full-stack **data engineering + analytics + visualization** project that automates extraction, cleaning, and exploration of **10 years of historical U.S. temperature data**.  
Includes a complete **ETL pipeline**, **statistical engine**, and a **Tkinter Desktop Dashboard**.

---

![Python](https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-150458?style=for-the-badge&logo=pandas)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-green?style=for-the-badge)
![Matplotlib](https://img.shields.io/badge/Matplotlib-Visualizations-orange?style=for-the-badge)
![Seaborn](https://img.shields.io/badge/Seaborn-Statistical%20Plots-blue?style=for-the-badge)

---

## 📌 Overview

This tool analyzes **daily temperature data (2014–2024)** across 5 U.S. states:

- Washington (WA)  
- Massachusetts (MA)  
- Texas (TX)  
- Illinois (IL)  
- Wisconsin (WI)

It identifies patterns in **seasonality**, **volatility**, and **long-term climate trends** using automated ETL + statistical modeling.

---

## 🎯 Key Features

### 🔄 Automated ETL Pipeline
- Downloads 10-year temperature datasets via **Open-Meteo API**
- Cleans missing values using **linear interpolation**
- Normalizes columns and merges multi-state data
- Stores outputs in `/outputs/` and `/data/`

### 📊 Statistical Engine
- Mean, Median, Mode  
- Variance, Standard Deviation  
- Seasonal Decomposition  
- Correlation Matrix across 5 states  

### 📈 Visualization Layer
- 30-Day Moving Average  
- Boxplots  
- Correlation Heatmaps  
- Multi-year seasonal overlays  
- All plots saved automatically to `/plots/`

### 🖥️ Interactive Desktop Dashboard (Tkinter)
- Load cleaned datasets  
- Searchable data tables  
- Embedded Matplotlib charts  
- Executive summary panel  
- Export snapshot reports  

### 📝 Automated Reporting
Each run creates an auto-generated Markdown report.


## 🚀 How to Run

### 1. Install Dependencies
```bash
pip install pandas numpy matplotlib seaborn requests tabulate statsmodels pillow
```

### 2. Data Ingestion
Download the latest 10-year weather dataset using the Open-Meteo API:

```bash
python download_data.py
```

### 3. Run Analysis & Launch Dashboard
This processes data, generates plots & reports, and launches the GUI.

```bash
python assignment1_temp_analysis.py
```

## 📂 Project Structure
```plaintext
├── assignment1_temp_analysis.py   # Main Application Logic (Analysis + GUI)
├── download_data.py               # Data Fetcher Script (Open-Meteo API)
├── data/                          # Raw CSV datasets
├── outputs/                       # Generated Reports & Cleaned Data
│   ├── report.md                  # Automated Executive Summary (Markdown)
│   └── overall_stats.csv          # Statistical Aggregation
├── plots/                         # Generated Visualization Images
└── README.md                      # Project Documentation
```

## 🛠️ Tech Stack
- Python 3.13  
- Pandas, NumPy  
- Matplotlib, Seaborn  
- Tkinter  
- Open-Meteo Historical Weather API  

## 📈 Example Insights (from 10-year analysis)

| Metric                     | Insight                                      |
|---------------------------|-----------------------------------------------|
| Hottest State             | Texas — Avg Temp: 19.1°C                      |
| Most Volatile Temperatures| Wisconsin — StdDev: 11.9                      |
| Strongest Correlation     | Washington ↔ Massachusetts seasonal alignment |

## 🤝 Contributing
Pull requests and feature ideas are welcome.


