# =====================================================================
# DELHI WEEKEND ESCAPE ANALYZER - PHASE 3: SQL RELATIONAL QUERIES
# =====================================================================
# Developer: Om
# Purpose: SQLite Database Creation, Schema Porting, Window Functions,
#          and Business Intelligence CSV Extractions.
# =====================================================================

import sqlite3
import pandas as pd
import os

print("🗄️ Starting Phase 3: SQL Relational Database Management...")

# ==========================================
# STEP 1: CONFIGURE DIRECTORIES & DATABASE
# ==========================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
CSV_PATH = os.path.join(PROCESSED_DIR, "cleaned_seasonal_data.csv")
DB_PATH = os.path.join(BASE_DIR, "delhi_trips.db")

# Verify that our cleaned data exists before building the database
if not os.path.exists(CSV_PATH):
    raise FileNotFoundError(
        f"❌ Cleaned seasonal data not found at: {CSV_PATH}. Please run analysis.py first!"
    )

# Establish a connection to our SQLite database
print(f"🔌 Connecting/Creating relational database at: {DB_PATH}")
conn = sqlite3.connect(DB_PATH)

# ==========================================
# STEP 2: LOAD CSV INTO SQLITE TABLE
# ==========================================
print("📥 Porting cleaned_seasonal_data.csv into 'seasonal_destinations' table...")
df = pd.read_csv(CSV_PATH)
df.to_sql('seasonal_destinations', conn, if_exists='replace', index=False)
print("✅ Table loaded successfully!")

# ==========================================
# STEP 3: EXECUTE PRODUCT ANALYTICS QUERIES
# ==========================================

# --- Query 1: Weekend Friendly Rankings (Using Window Functions) ---
print("\n🔍 Query 1: Running Monthly Rankings for Weekend Friendly Trips...")
query_weekend = """
SELECT 
    Month_Num,
    Month_Name,
    Destination,
    Distance_km,
    Rating,
    Seasonal_Value_Score,
    Destination_Strategic_Tag,
    RANK() OVER (PARTITION BY Month_Name ORDER BY Seasonal_Value_Score DESC) as Rank_In_Month
FROM seasonal_destinations
WHERE Trip_Duration_Tag = 'Weekend Friendly'
ORDER BY Month_Num ASC, Rank_In_Month ASC;
"""
df_weekend = pd.read_sql_query(query_weekend, conn)
weekend_csv = os.path.join(PROCESSED_DIR, "sql_weekend_rankings.csv")
df_weekend.to_csv(weekend_csv, index=False)
print(df_weekend)
print(f"💾 Saved Weekend rankings to: {weekend_csv} \n")

# --- Query 2: 4-5 Day Extended Trip Rankings (Using Window Functions) ---
print("🔍 Query 2: Running Monthly Rankings for Extended Trips...")
query_extended = """
SELECT 
    Month_Num,
    Month_Name,
    Destination,
    Distance_km,
    Rating,
    Seasonal_Value_Score,
    Destination_Strategic_Tag,
    RANK() OVER (PARTITION BY Month_Name ORDER BY Seasonal_Value_Score DESC) as Rank_In_Month
FROM seasonal_destinations
WHERE Trip_Duration_Tag = '4-5 Day Extended Trip'
ORDER BY Month_Num ASC, Rank_In_Month ASC;
"""
df_extended = pd.read_sql_query(query_extended, conn)
extended_csv = os.path.join(PROCESSED_DIR, "sql_extended_rankings.csv")
df_extended.to_csv(extended_csv, index=False)
print(df_extended)
print(f"💾 Saved Extended rankings to: {extended_csv} \n")

# --- Query 3: Year-Round "Offbeat Hidden Gems" Finder ---
print("🔍 Query 3: Extracting All Seasonal 'Offbeat Hidden Gems'...")
query_gems = """
SELECT 
    Month_Num,
    Month_Name,
    Destination,
    State,
    Distance_km,
    Avg_Bus_Fare_INR,
    Rating,
    Seasonal_Value_Score
FROM seasonal_destinations
WHERE Destination_Strategic_Tag = 'Offbeat Hidden Gem'
ORDER BY Month_Num ASC, Seasonal_Value_Score DESC;
"""
df_gems = pd.read_sql_query(query_gems, conn)
gems_csv = os.path.join(PROCESSED_DIR, "sql_hidden_gems.csv")
df_gems.to_csv(gems_csv, index=False)
print(df_gems)
print(f"💾 Saved Hidden Gems list to: {gems_csv} \n")

# --- Query 4: Category Supply Arbitrage (Aggregation & Grouping) ---
print("🔍 Query 4: Running Category Supply Arbitrage Analysis...")
query_arbitrage = """
SELECT 
    Month_Num,
    Month_Name,
    Category,
    COUNT(*) as Total_Destinations,
    ROUND(AVG(Seasonal_Crowd_Score), 2) as Avg_Crowd_Score,
    ROUND(AVG(Seasonal_Value_Score), 4) as Avg_Value_Score
FROM seasonal_destinations
GROUP BY Month_Name, Category
ORDER BY Month_Num ASC, Avg_Value_Score DESC;
"""
df_arbitrage = pd.read_sql_query(query_arbitrage, conn)
arbitrage_csv = os.path.join(PROCESSED_DIR, "sql_supply_arbitrage.csv")
df_arbitrage.to_csv(arbitrage_csv, index=False)
print(df_arbitrage)
print(f"💾 Saved Arbitrage analysis to: {arbitrage_csv} \n")

# ==========================================
# STEP 4: CLOSE DATABASE CONNECTION
# ==========================================
conn.close()
print("🎉 SQL EXECUTIONS COMPLETE & DATABASE CONNECTION CLOSED SECURELY!")
print("📁 All SQL tables generated and exported to CSV files successfully.")