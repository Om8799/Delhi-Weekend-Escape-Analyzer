# 🧭 Delhi Weekend Escape Analyzer & Route Optimizer

An end-to-end data engineering, relational database, and business intelligence application. This system models, transforms, queries, and visualizes seasonal travel patterns and transit data originating from Kashmiri Gate ISBT, Delhi.

![Dashboard Preview](Dashboard%20Picture.png)

---

## 🛠️ Project Architecture & Data Flow

This project features a 3-tiered data engine that handles raw inputs, dynamic temporal expansions, structured relational modeling, and zero-latency executive visuals:

```text
[Raw CSV Inputs] 
       │ (Weather/Location parameters)
       ▼
[Python ETL Pipeline (analysis.py)] ──► Programmatic Cartesian Expansion (288 route profiles)
       │
       ▼
[SQLite DB Engine (delhi_trips.db)] ──► Schema optimization, window functions, and views
       │
       ▼
[Executive Dashboard (Excel/VBA)]  ──► Slicers, dual Y-axis charts, and non-array lookup indices
```

---

## 📁 Repository Structure

*   **`data/`**: Structured data directories.
    *   **`raw_data/`**: Source configuration arrays including weather indices, baseline paths (`isbt_routes.csv`), and destination rankings. *(Note: Large historic background files over 100MB are kept locally via `.gitignore`).*
    *   **`processed/`**: Clean pipeline exports, including custom SQLite query outputs and seasonal tables.
*   **`analysis.py`**: Automated Python ETL pipeline built with Pandas and NumPy.
*   **`sql_analysis.py`**: SQLite database deployment, indexing, and window partitioning queries.
*   **`Delhi_Weekend_Escape_Dashboard.xlsx`**: Interactive MS Excel decision-support interface.
*   **`delhi_trips.db`**: Relational SQLite database container.
*   **`Project_PRD.docx`**: High-level Product Requirements Document.

---

## ⚡ Tier 1: Dynamic Python ETL Pipeline (`analysis.py`)

To evaluate destinations through a seasonal lens, static 24-point spatial records were programmatically expanded using **vectorized NumPy and Pandas processes**:

1.  **Temporal Cartesian Cross-Join:** Multiplied base locations against a 12-month calendar array to calculate monthly variables, expanding baseline routes into 288 distinct configurations.
2.  **Weather Suitability Coefficient Engine:** Programmed a conditional matrix that dynamically drops seasonal values for mountain areas during monsoons ($0.60$ landslide penalty) and plains destinations during extreme heatwaves ($0.40$). Peak winter and autumn periods receive performance multipliers of up to $1.30$.
3.  **Logarithmic Curve Smoothing:** Normalized skewed raw review volumes using natural logarithm smoothing plus one:
    $$Log\text{ }Crowd\text{ }Base = \ln(Review\text{ }Count + 1)$$
4.  **Multi-Dimensional Hero Metric:** Computed a weighted **Seasonal Value Score (SVS)** balancing crowd mitigation ($50\%$), proximity ($30\%$), and rating ($20\%$), adjusted by the active weather coefficient:
    $$SVS = \left( \left(\frac{1}{\text{Seasonal Crowd Score}} \times 0.5\right) + \left((1 - \text{Norm Distance}) \times 0.3\right) + \left(\frac{\text{Rating}}{5} \times 0.2\right) \right) \times \text{Weather Multiplier}$$

---

## 🗄️ Tier 2: SQLite Relational Analytics (`sql_analysis.py`)

The pipeline loads the transformed dataset directly into an optimized SQLite database (`delhi_trips.db`) to partition data cleanly for the reporting layer.

*   **Window Partitioning Queries:** Implemented `RANK() OVER (PARTITION BY Month_Name ORDER BY Seasonal_Value_Score DESC)` statements to segregate destinations into clean monthly recommendations.
*   **Multi-Bracket Categorization:** Segregated destinations by proximity boundaries to isolate standard **Weekend Friendly** ($\le 250\text{ km}$) and **4-5 Day Extended** ($> 250\text{ km}$) brackets.
*   **Supply Arbitrage Analysis:** Aggregated and grouped category data to calculate category-by-category supply advantages, identifying top-performing escape profiles.

---

## 📊 Tier 3: Interactive Executive Dashboard

The interactive layer is engineered in Microsoft Excel and operates on a zero-latency layout controlled entirely by the user's slicer selection:

*   **Dynamic Month & Profile Slicers:** Connected to dual Pivot Table configurations on the back-end calculations tab.
*   **Non-Array Multi-Criteria Lookups:** Utilizes standard-syntax formulas to search across multiple conditions without taxing spreadsheet calculation speeds:
    ```excel
    =IF(Pivot_calculation!$K$1="Weekend Friendly", INDEX(SQL_Ranking!$C$2:$C$200, MATCH(1, INDEX((SQL_Ranking!$B$2:$B$200=Pivot_calculation!$J$3)*(SQL_Ranking!$H$2:$H$200=$A10), 0), 0)), INDEX(SQL_Ranking!$L$2:$L$200, MATCH(1, INDEX((SQL_Ranking!$K$2:$K$200=Pivot_calculation!$J$3)*(SQL_Ranking!$Q$2:$Q$200=$A10), 0), 0)))
    ```
*   **Double-Y Axis Visualizations:** Solves scale distortion issues by plotting high-value crowd scores ($9.5\text{ to }11.5$) and small-decimal value scores ($0.15\text{ to }0.55$) on independent secondary vertical axes.

---

## 📈 Strategic Insights Discovered

1.  **The Monsoon Pivot (July-August):** Safe, heritage-focused plain destinations (like Rajasthan or Uttar Pradesh) dynamically displace mountain routes at the top of the recommendation engine during high-risk monsoon months.
2.  **The Summer Crowding Trap (May-June):** Hill stations see their lowest efficiency in summer. Due to extreme school vacation crowd spikes, their SVS drops by $35\%$, flagging offbeat valleys as higher-value choices during these peak months.
3.  **The Autumn Sweet Spot:** October and November yield the highest overall average Seasonal Value Scores due to pleasant weather across both plains and mountains combined with standard crowd baselines.

---

## 🚀 How to Run locally

1.  Clone this repository:
    ```bash
    git clone https://github.com/YOUR_GITHUB_USERNAME/delhi-weekend-escape-analyzer.git
    ```
2.  Run the Python ETL processing step:
    ```bash
    python analysis.py
    ```
3.  Deploy the database and export query tables:
    ```bash
    python sql_analysis.py
    ```
4.  Open `Delhi_Weekend_Escape_Dashboard.xlsx` in Microsoft Excel to interact with the executive visualizations!

