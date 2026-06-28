# =====================================================================
# DELHI WEEKEND ESCAPE ANALYZER - PHASE 2: SEASONAL ETL PIPELINE
# =====================================================================
# Developer: Om
# Purpose: Advanced Data Transformation, Temporal Expansion,
#          Vectorized Math Scaling, and Strategic Recommendation Tags.
# =====================================================================

import pandas as pd
import numpy as np
import os
import warnings

# Suppress warnings to keep our terminal outputs clean and professional
warnings.filterwarnings('ignore')

print("🚀 Starting Phase 2: Python Advanced Temporal ETL Pipeline...\n")

# ==========================================
# STEP 1: CONFIGURE FILE DIRECTORIES
# ==========================================

# Define absolute pathways to prevent issues with relative folder paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_PATH = os.path.join(BASE_DIR, "data", "raw_data", "isbt_routes.csv")
PROCESSED_PATH = os.path.join(BASE_DIR, "data", "processed", "cleaned_seasonal_data.csv")

print(f"📁 Loading raw baseline travel routes from: RAW_PATH {RAW_PATH}")
df = pd.read_csv(RAW_PATH)
print(df.head, "\n")

# ==========================================
# STEP 2: TEMPORAL CARTESIAN MERGE (CROSS-JOIN)
# ==========================================

# Defining 12-month calendar mapping table
print("📅 12-month calendar")
months_df = pd.DataFrame({
    'Month_Num': range(1, 13),
    'Month_Name': ['January', 'February', 'March', 'April', 'May', 'June', 
                   'July', 'August', 'September', 'October', 'November', 'December']
})
print(months_df, "\n")

# To perform a cross-join in Pandas, we assign a temporary 'key' to both dataframes, 
# merge them on that key, and then drop the temporary column.
df['key'] = 1
months_df['key'] = 1
expanded_df = pd.merge(df, months_df, on='key').drop('key', axis=1)
print(f"🔄 Cross-join complete: Expanded 24 base rows into {expanded_df.shape[0]} seasonal records.")
print(expanded_df)

# ==========================================
# STEP 3: CONSTRUCT THE DYNAMIC WEATHER SYSTEM
# ==========================================
def calculate_weather_multiplier(row):
    """
    Computes a seasonal weather coefficient based on the destination's 
    state, category, and month of travel.
    """
    category = row['Category']
    month = row['Month_Num']
    state = row['State']
    
    # Mountain Escapes (Himachal Pradesh & Uttarakhand)
    if category in ['Hill Station', 'Adventure', 'Hidden Gem'] and state in ['Himachal Pradesh', 'Uttarakhand']:
        if month in [5, 6, 10, 11]:  # Peak Season: pleasant spring and autumn weather
            return 1.25
        if month in [7, 8]:          # Dangerous Monsoon season (landslide risks)
            return 0.60
        return 1.0
        
    # Plains & Heritage Escapes (Rajasthan, Punjab, Uttar Pradesh)
    if state in ['Rajasthan', 'Punjab', 'Uttar Pradesh']:
        if month in [5, 6, 7]:       # Off-season: extreme summer heat waves
            return 0.40
        if month in [11, 12, 1, 2]:  # Peak winter travel season
            return 1.30
        return 1.0
        
    return 1.0 # Standard baseline weather conditions

print("🌡️ Calculating weather suitability coefficients...")
expanded_df['Weather_Multiplier'] = expanded_df.apply(calculate_weather_multiplier, axis=1)
print(expanded_df,"\n")
# ==========================================
# STEP 4: VECTORIZED VARIABLE SCALING VIA NUMPY
# ==========================================
# A. Compress extreme review variances using Natural Logarithm + 1 scaling
print("After Compressing the review variance")
expanded_df['Log_Crowd_Base'] = np.log1p(expanded_df['Review_Count'])
print(expanded_df,"\n")

# B. Model dynamic crowd fluctuations for peak months (e.g., summer vacation spikes crowd in hill stations)
expanded_df['Seasonal_Crowd_Score'] = np.where(
    (expanded_df['Category'] == 'Hill Station') & (expanded_df['Month_Num'].isin([5, 6])),
    expanded_df['Log_Crowd_Base'] * 1.40, # Apply a 40% crowd spike penalty
    expanded_df['Log_Crowd_Base']
)
print("After adding Seasonal crowd effect")
print(expanded_df, "\n")

# C. Normalize distance metrics using Min-Max scaling (0.0 to 1.0 range)
min_dist = expanded_df['Distance_km'].min()
max_dist = expanded_df['Distance_km'].max()
expanded_df['Distance_Norm'] = (expanded_df['Distance_km'] - min_dist) / (max_dist - min_dist)
print("After Normalize distance")
print(expanded_df, "\n")

# ==========================================
# STEP 5: COMPUTE CUSTOM HERO METRIC (SVS)
# ==========================================
# The Seasonal Value Score formula balances:
# - Low Crowds (50% weight)
# - Travel Proximity (30% weight)
# - Star Rating (20% weight)
# This raw score is scaled by our seasonal weather multiplier.
expanded_df['Seasonal_Value_Score'] = (
    ((1.0 / expanded_df['Seasonal_Crowd_Score']) * 0.5) + 
    ((1.0 - expanded_df['Distance_Norm']) * 0.3) + 
    ((expanded_df['Rating'] / 5.0) * 0.2)
) * expanded_df['Weather_Multiplier']
expanded_df['Seasonal_Value_Score'] = expanded_df['Seasonal_Value_Score'].round(4) 
print("After SVS calculation")
print(expanded_df, "\n")

# ==========================================
# STEP 6: SEGMENTATION & CLASSIFICATION
# ==========================================
# Segment trip durations based on physical distance constraints
expanded_df['Trip_Duration_Tag'] = np.where(
    expanded_df['Distance_km'] <= 250, 
    'Weekend Friendly', 
    '4-5 Day Extended Trip'
)

# Assign strategic tags (Offbeat Hidden Gems vs. Overcrowded Hubs)
median_crowd = expanded_df['Seasonal_Crowd_Score'].median()
quantile_80_crowd = expanded_df['Seasonal_Crowd_Score'].quantile(0.80)

def assign_strategic_tags(row):
    if row['Seasonal_Crowd_Score'] < median_crowd and row['Rating'] >= 4.3:
        return 'Offbeat Hidden Gem'
    elif row['Seasonal_Crowd_Score'] >= quantile_80_crowd:
        return 'Overcrowded Hub'
    return 'Standard Worth Visiting'

expanded_df['Destination_Strategic_Tag'] = expanded_df.apply(assign_strategic_tags, axis=1)

# Calculate a value-per-rupee metric for budget-focused travelers
expanded_df['Value_Per_Rupee'] = (expanded_df['Rating'] / expanded_df['Avg_Bus_Fare_INR']).round(5)

# ==========================================
# STEP 7: DIRECTORY VERIFICATION & FILE EXPORT
# ==========================================
# Ensure our processed folder path exists
os.makedirs(os.path.dirname(PROCESSED_PATH), exist_ok=True)
expanded_df.to_csv(PROCESSED_PATH, index=False)

print("\n🎉 ETL PIPELINE EXECUTED SUCCESSFULLY!")
print(f"📁 Processed dataset saved to: {PROCESSED_PATH} \n")
print("The Final Expaned DataFrame")
print(expanded_df, "\n")
print("\n--- SAMPLE RECOMMENDER PREVIEW (First 5 Rows) ---")
print(expanded_df[['Destination', 'Month_Name', 'Seasonal_Crowd_Score', 'Seasonal_Value_Score', 'Destination_Strategic_Tag']].head())