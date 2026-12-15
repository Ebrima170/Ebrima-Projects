
#%%
#####========Ebrima Sissoko=============########
#------Final Project-------------########
#%%%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import warnings
warnings.filterwarnings("ignore")

sns.set_style("whitegrid")
sns.set_context("talk")

#%%[Markdown]

'''
https://app-473468067049.us-central1.run.app/

'''

#%%
###------Data Preparation------####


#%%
#Import only the needed columns
cols_needed = [
    "CRASH DATE", 
    "CRASH TIME",
    "BOROUGH",
    "ZIP CODE",
    "LOCATION",
    "ON STREET NAME",
    "NUMBER OF PERSONS INJURED",
    "NUMBER OF PERSONS KILLED",
    "CONTRIBUTING FACTOR VEHICLE 1",
    "VEHICLE TYPE CODE 1",
    "NUMBER OF CYCLIST INJURED",
    "NUMBER OF CYCLIST KILLED",
    "NUMBER OF MOTORIST INJURED",
    "NUMBER OF MOTORIST KILLED"

 
]

#Define the data type of the columns 
dtype_dict = {
    "BOROUGH": "category",
    "ZIP CODE": "string",  # keep as string to preserve leading zeros
    "LOCATION": "string",
    "ON STREET NAME": "string",
    "NUMBER OF PERSONS INJURED": "Int16",
    "NUMBER OF PERSONS KILLED": "Int16",
    "CONTRIBUTING FACTOR VEHICLE 1": "category",
    "VEHICLE TYPE CODE 1": "category",
    "NUMBER OF CYCLIST INJURED": "Int16",
    "NUMBER OF CYCLIST KILLED": "Int16",
    "NUMBER OF MOTORIST INJURED": "Int16",
    "NUMBER OF MOTORIST KILLED": "Int16"
   
 
}

#%%
# ------Data Loading-----####
# import pandas as pd

path = r"C:\Users\Ebrima\Desktop\GWU_Msc Notes\2nd Sem GWU\Motor_Vehicle_Collisions_-_Crashes.csv"

filtered_chunks = []

for chunk in pd.read_csv(
        path,
        usecols=cols_needed,
        dtype=dtype_dict,
        parse_dates=["CRASH DATE"],
        chunksize=200_000):

    # Filter early (CRITICAL)
    chunk = chunk[
        (chunk["CRASH DATE"] >= "2022-01-01") &
        (chunk["CRASH DATE"] <= "2022-12-31")
    ]

    filtered_chunks.append(chunk)

# Now safe to concatenate (much smaller data)
df_raw = pd.concat(filtered_chunks, ignore_index=True) #Dataframe

df = df_raw.copy()

#print(df.shape)
#print(df.info())
#print(len(df)) #number of observations
#%%
#------Data Cleaning-----#####
# STANDARDIZE COLUMN NAMES ONCE
#============================================================
df.columns = (
    df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.replace("-", "_")
)


print(df.columns)
#%%
##---- Fix categorical columns with the correct dtype----####
cat_fix_cols = [
    "borough",
    "contributing_factor_vehicle_1",
    "vehicle_type_code_1",
]

for col in cat_fix_cols:
    df[col] = df[col].astype("category")

# Convert crash time → hour

df["crash_hour"] = pd.to_datetime(
    df["crash_time"], format="%H:%M", errors="coerce"
).dt.hour.astype("Int8") 


# Drop original time column
if "crash_time" in df.columns:
    df.drop(columns=["crash_time"], inplace=True)



numeric_cols = df.select_dtypes(include=[np.number]).columns
categorical_cols = df.select_dtypes(include=['object', 'category']).columns
date_col = df.select_dtypes(include=['datetime']).columns

print(f"Number of numeric columns: {len(numeric_cols)}")
print(f"Number of categorical columns: {len(categorical_cols)}")
print(f"Number of date columns: {len(date_col)}")

# %%Print the first 5 rows of the data as string
print(f'Five first Observations: {df.head().to_string()}')

#%% 
# Check for missing values
print(f'Missing Values:\n{df.isnull().sum()}')

#%% ------
# -------Handling Missing Data----####
#=====================================================#######

# Fill categorical missing with unknown
cat_cols = [
    "borough",
    "contributing_factor_vehicle_1",
    "vehicle_type_code_1"
]

for col in cat_cols:
    df[col] = df[col].astype("category")
    
    if "unknown" not in df[col].cat.categories:
        df[col] = df[col].cat.add_categories(["unknown"])
    
    df[col] = df[col].fillna("unknown")

#print(df[cat_cols].head())

#Handle missing zipcodes
# ZIP CODE
df["zip_code"] = df["zip_code"].str.strip().fillna("unknown").astype("category")
#print(df["zip_code"].head())

#Handle location cordinates
# LOCATION → coordinates
if "location" in df.columns:
    # Uses a regex that is less sensitive to extra spaces
    coords = df["location"].str.extract(r"\(([^,]+),\s*([^)]+)\)")
    df["latitude"] = pd.to_numeric(coords[0], errors="coerce")
    df["longitude"] = pd.to_numeric(coords[1], errors="coerce")
    df.drop(columns=["location"], inplace=True)

# STREET NAME
df["on_street_name"] = df["on_street_name"].str.strip().str.title().fillna("Unknown")
#print(df["on_street_name"].head())

# Fill numeric missing with 0 (assuming missing means no injuries/kills)
num_cols = [
    "number_of_persons_injured",
    "number_of_persons_killed",
    "number_of_cyclist_injured",
    "number_of_cyclist_killed",
    "number_of_motorist_injured",
    "number_of_motorist_killed"
]

df[num_cols] = df[num_cols].fillna(0)

# Remove invalid values
for col in num_cols:
    df = df[df[col] >= 0]

#%%
#Confirm no missing values exists
print(f'Missing Values After Cleaning:\n{df.isnull().sum()}')

#%%
###------Feature Engineering (Core Features for EDA)------####

#-----------------------------------
# 1. Temporal Features
#-----------------------------------
df["year"] = df["crash_date"].dt.year

month_order = ["January", "February", "March", "April", "May", "June", 
               "July", "August", "September", "October", "November", "December"]
df["month"] = pd.Categorical(df["crash_date"].dt.month_name(), 
                             categories=month_order, 
                             ordered=True)

#df["day_of_week"] = df["crash_date"].dt.day_name()

# Categorical Day of Week ensures chronological sorting in plots
days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
df["day_of_week"] = pd.Categorical(
    df["crash_date"].dt.day_name(), 
    categories=days_order, 
    ordered=True)

#-----------------------------------
# 2. Severity Features
#-----------------------------------
df["total_injured"] = df["number_of_persons_injured"]
df["total_killed"] = df["number_of_persons_killed"]

#-----------------------------------
# 3. Optional: Fatal Indicator (for analysis, not modeling)
#-----------------------------------
df["fatal_crash"] = (df["total_killed"] > 0).astype(int)

#-----------------------------------
# Validation
#-----------------------------------
print(df[[
    "crash_date",
    "year",
    "month",
    "day_of_week",
    "total_injured",
    "total_killed",
    "fatal_crash"
]].head().to_string())

print(f'Fatal Crash Value Counts:\n{df["fatal_crash"].value_counts()}')

#%%
print(df.info())

#%%
###------Feature Engineering (Step 2: Behavioral + Risk Features)------####

#-----------------------------------
# 1. Weekend Indicator
#-----------------------------------
df["is_weekend"] = df["day_of_week"].isin(["Saturday", "Sunday"]).astype(int)
df["is_weekday"] = df["day_of_week"].isin(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]).astype(int)


#-----------------------------------
# 2. Time of Day Buckets
#-----------------------------------
def get_time_of_day(hour):
    if pd.isna(hour):
        return "Unknown"
    elif 5 <= hour < 12:
        return "Morning"
    elif 12 <= hour < 17:
        return "Afternoon"
    elif 17 <= hour < 21:
        return "Evening"
    else:
        return "Night"

df["time_of_day"] = df["crash_hour"].apply(get_time_of_day)

df["time_of_day"] = pd.Categorical(
    df["time_of_day"],
    categories=["Morning", "Afternoon", "Evening", "Night", "Unknown"],
    ordered=True
)
#%%
df["time_of_day"] = df["time_of_day"].cat.remove_unused_categories()
#%%
#-----------------------------------
# 3. Severity Index
#-----------------------------------
# Weight fatalities higher than injuries
df["severity_index"] = df["total_injured"] + (5 * df["total_killed"])


#-----------------------------------
# 4. High Injury Crash Indicator
#-----------------------------------
threshold = df["total_injured"].quantile(0.90)

df["high_injury_crash"] = (df["total_injured"] >= threshold).astype(int)


#-----------------------------------
# Validation
#-----------------------------------
print(df[[
    "crash_hour",
    "time_of_day",
    "is_weekend",
    "is_weekday",
    "total_injured",
    "total_killed",
    "severity_index",
    "high_injury_crash"
]].head().to_string())

print(df["time_of_day"].value_counts())
print(df["is_weekend"].value_counts())
print(df["is_weekday"].value_counts())
print(df["high_injury_crash"].value_counts())


#%% Remove Noise
###------Data Preprocessing: Category Reduction------####

#-----------------------------------
# 1. Contributing Factor (Top 10)
#-----------------------------------
top_factors = (
    df["contributing_factor_vehicle_1"]
    .value_counts()
    .nlargest(10)
    .index
)

df["factor_grouped"] = df["contributing_factor_vehicle_1"].astype(object).where(
    df["contributing_factor_vehicle_1"].isin(top_factors), "All Other Factors").astype("category")

df["factor_grouped"] = df["factor_grouped"].astype("category")


#-----------------------------------
# 2. Vehicle Type (Top 10)
#-----------------------------------
top_vehicles = (
    df["vehicle_type_code_1"]
    .value_counts()
    .nlargest(10)
    .index
)

df["vehicle_grouped"] = df["vehicle_type_code_1"].astype(object).where(
    df["vehicle_type_code_1"].isin(top_vehicles), "All Other Vehicles").astype("category")

df["vehicle_grouped"] = df["vehicle_grouped"].astype("category")


#-----------------------------------
# Validation
#-----------------------------------
print(f'Contributing Factor Group: {df["factor_grouped"].value_counts()}')
#-----------
print(f'Vehicle Type Group: {df["vehicle_grouped"].value_counts()}')


#%%
###------Descriptive Statistics------####
# Provides a mathematical summary of engineered features before visual exploration.

# 1. Numerical Summary of Severity Metrics
numerical_summary_cols = ["total_injured", "total_killed", "severity_index", "crash_hour"]
print("\n--- Numerical Summary (Severity & Time) ---")
print(df[numerical_summary_cols].describe())

# 2. Categorical Summary (Top Boroughs and Grouped Factors)
categorical_summary_cols = ["borough", "time_of_day", "factor_grouped", "vehicle_grouped"]
print("\n--- Categorical Summary ---")
print(df[categorical_summary_cols].describe())

# 3. High-level Impact Metrics
print(f"\nTotal Injuries: {df['total_injured'].sum()}")
print(f"Total Fatalities: {df['total_killed'].sum()}")

#%%
###------EDA: Univariate Analysis------####

 # Larger, more professional fonts for presentation

#-----------------------------------
# 1 & 2. Temporal Analysis: Month and Day (Subplots)
#-----------------------------------
fig, axes = plt.subplots(1, 2, figsize=(20, 7))

# Chart 1: Crashes by Month
sns.countplot(data=df, x="month", palette="viridis", edgecolor=".3", 
              order=df["month"].value_counts().index, ax=axes[0])
axes[0].set_title("Busiest Months: Crash Volume per Month", pad=20)
axes[0].set_xlabel("Month")
axes[0].set_ylabel("Count")
axes[0].tick_params(axis='x', rotation=45)
for container in axes[0].containers:
    axes[0].bar_label(container, fmt='%d', padding=3, fontsize=12)

# Chart 2: Crashes by Day of Week
sns.countplot(data=df, x="day_of_week", palette="crest", edgecolor=".3", 
              order=df["day_of_week"].value_counts().index, ax=axes[1])
axes[1].set_title("Weekly Patterns: Crashes by Day", pad=20)
axes[1].set_xlabel("Day of Week")
axes[1].set_ylabel("Count")
axes[1].tick_params(axis='x', rotation=45)
for container in axes[1].containers:
    axes[1].bar_label(container, fmt='%d', padding=3, fontsize=12)

sns.despine()
plt.tight_layout()
plt.show()


#-----------------------------------
# 3. Crashes by Time of Day
#-----------------------------------
plt.figure(figsize=(10, 6))
ax = sns.countplot(data=df, x="time_of_day", palette="magma", edgecolor=".3", 
                  order=df["time_of_day"].value_counts().index)
plt.title("Diurnal Risk: Crashes by Time Segment", pad=20)
for container in ax.containers:
    ax.bar_label(container, fmt='%d', padding=3, fontsize=12)
sns.despine()
plt.show()


#-----------------------------------
# 4. Total Injured Distribution
#-----------------------------------
plt.figure(figsize=(10, 6))
sns.histplot(df["total_injured"], bins=30, kde=True, color="#2E86C1", edgecolor="white")
plt.title("Injury Intensity: Distribution of Total Injured", pad=20)
plt.xlim(0, 10) # Focused view as most values are low
sns.despine()
plt.show()


#-----------------------------------
# 5. Total Killed Distribution
#-----------------------------------
plt.figure(figsize=(10, 6))
sns.histplot(df["total_killed"], bins=15, color="#C0392B", edgecolor="white")
plt.title("Fatality Intensity (Log Scale)", pad=20)
plt.yscale('log') # Log scale helps see the small number of fatalities
sns.despine()
plt.show()


#-----------------------------------
# 6. Top Contributing Factors
#-----------------------------------
top_factor_order = df["factor_grouped"].value_counts().index
plt.figure(figsize=(12, 7))
ax = sns.countplot(
    data=df,
    y="factor_grouped",
    order=top_factor_order,
    palette="mako",
    edgecolor=".3"
)
plt.title("Primary Drivers: Top Contributing Factors", pad=20)
plt.xlabel("Number of Crashes")
plt.ylabel("")
for container in ax.containers:
    ax.bar_label(container, fmt='%d', padding=5, fontsize=12)
sns.despine()
plt.tight_layout()
plt.show()


#-----------------------------------
# 7. Vehicle Types
#-----------------------------------
plt.figure(figsize=(12, 7))
ax = sns.countplot(
    data=df,
    y="vehicle_grouped",
    order=df["vehicle_grouped"].value_counts().index,
    palette="rocket",
    edgecolor=".3"
)
plt.title("Involved Fleet: Vehicle Types in Crashes", pad=20)
for container in ax.containers:
    ax.bar_label(container, fmt='%d', padding=5, fontsize=12)
sns.despine()
plt.show()


#-----------------------------------
# 8. Borough Distribution
#-----------------------------------
plt.figure(figsize=(10, 6))
ax = sns.countplot(data=df, x="borough", palette="flare", edgecolor=".3", 
              order=df["borough"].value_counts().index)
plt.title("Geographic Cluster: Crashes by Borough", pad=20)
plt.xticks(rotation=45)
for container in ax.containers:
    ax.bar_label(container, fmt='%d', padding=3, fontsize=12)
sns.despine()
plt.show()

#%%
###------EDA: Bivariate Analysis------####

sns.set_style("white")
sns.set_context("notebook", font_scale=1.1)

#-----------------------------------
# 1. Injuries by Hour
#-----------------------------------
plt.figure(figsize=(12, 6))
sns.lineplot(data=df, x="crash_hour", y="total_injured", estimator="mean", 
             color="#2E86C1", linewidth=3, marker='o', markersize=8)
# Adding an area fill for visual weight
hour_means = df.groupby("crash_hour")["total_injured"].mean()
plt.fill_between(hour_means.index, hour_means.values, color="#2E86C1", alpha=0.1)

plt.title("Diurnal Trend: Average Injuries by Crash Hour", fontsize=16, pad=20)
plt.xlabel("Hour of Day (24h format)")
plt.ylabel("Mean Injury Count")
plt.xticks(range(0, 24))
sns.despine()
plt.show()


#-----------------------------------
# 2. Fatal Crashes by Time of Day
#-----------------------------------
plt.figure(figsize=(10, 6))
# Calculate order based on the mean fatal crash rate
order_lethality = df.groupby("time_of_day")["fatal_crash"].mean().sort_values(ascending=False).index
ax = sns.barplot(data=df, x="time_of_day", y="fatal_crash", estimator="mean", 
            palette="Reds_r", order=order_lethality, edgecolor=".3")
plt.title("Lethality Risk: Fatal Crash Rate by Time of Day", fontsize=16, pad=20)
plt.ylabel("Mean Fatal Crash Rate")
for container in ax.containers:
    ax.bar_label(container, fmt='%.4f', padding=3, fontsize=12)
sns.despine()
plt.show()


#-----------------------------------
# 3. Injuries by Borough
#-----------------------------------
plt.figure(figsize=(12, 6))
# Calculate order based on the average injuries
order_injuries = df.groupby("borough")["total_injured"].mean().sort_values(ascending=False).index
ax = sns.barplot(
    data=df,
    y="borough",
    x="total_injured",
    estimator="mean",
    palette="viridis",
    order=order_injuries,
    edgecolor=".3"
)
plt.title("Spatial Impact: Average Injuries by Borough", fontsize=16, pad=20)
plt.xlabel("Mean Injury Count")
for container in ax.containers:
    ax.bar_label(container, fmt='%.2f', padding=3, fontsize=12)
sns.despine()
plt.show()


#-----------------------------------
# 4. Top Causes vs Severity
#-----------------------------------
plt.figure(figsize=(12, 8))
# Sorting the order by mean injury count for a "ranking" effect
order = df.groupby("factor_grouped")["total_injured"].mean().sort_values(ascending=False).index

ax = sns.barplot(
    data=df,
    y="factor_grouped",
    x="total_injured",
    estimator="mean",
    palette="flare_r",
    order=order,
    edgecolor=".3"
)
plt.title("Severity Drivers: Average Injuries by Contributing Factor", fontsize=16, pad=20)
plt.xlabel("Mean Injury Count")
for container in ax.containers:
    ax.bar_label(container, fmt='%.2f', padding=5, fontsize=12)
sns.despine()
plt.show()

# Consolidating the Monthly Trend Plot with high-end design
if "month" in df.columns:
    monthly_trend = df.groupby("month").size()

    plt.figure(figsize=(12, 6))
    # Using the consistent blue and linewidth from your Bivariate Analysis
    sns.lineplot(x=monthly_trend.index.astype(str), y=monthly_trend.values, 
                 marker="o", color="#2E86C1", linewidth=3, markersize=10)
    
    # Aesthetic area fill
    plt.fill_between(range(len(monthly_trend)), monthly_trend.values, color="#2E86C1", alpha=0.1)

    plt.title("Seasonality Analysis: Monthly Crash Frequency (2022)", fontsize=16, pad=20)
    plt.xlabel("Month")
    plt.ylabel("Number of Crashes")
    plt.xticks(rotation=45) 
    sns.despine()
    plt.tight_layout()
    plt.show()

#------Bivariate Heatmap: Risk Matrix Analysis------####
if all(col in df.columns for col in ["total_injured", "day_of_week", "crash_hour"]):
    pivot = df.pivot_table(
        values="total_injured",
        index="day_of_week",
        columns="crash_hour",
        aggfunc="mean").fillna(0).astype(float)
    plt.figure(figsize=(14, 7))
    # Using YlGnBu (Yellow-Green-Blue) for superior professional readability
    sns.heatmap(
        pivot,
        cmap="YlGnBu",
        linewidths=0.5,
        cbar_kws={'label': 'Mean Injuries per Crash'}
    )

    plt.title("Risk Matrix: Average Injuries by Day and Hour", fontsize=16, pad=20)
    plt.xlabel("Hour of Day (24h Format)", fontsize=12)
    plt.ylabel("Day of Week", fontsize=12)
    plt.tight_layout()
    plt.show()

#%%
#------Multivariate Analysis 1: Correlation of Impact Metrics------####
# Objective: Identifies feature importance and relationship between injury types
corr_cols = [
    "total_injured", "total_killed", "severity_index",
    "number_of_cyclist_injured", "number_of_motorist_injured"
]

plt.figure(figsize=(10, 8))
sns.heatmap(df[corr_cols].corr(), annot=True, cmap="RdBu_r", fmt=".2f", center=0)
plt.title("Correlation Matrix: Injury and Fatality Metrics", fontsize=16, pad=20)
plt.tight_layout()
plt.show()


#------Multivariate Analysis 2: Factor Impact by Borough------####
# Objective: Understand leading causes and assess effects geographically
# We filter for the top 5 factors to keep the visual professional and readable
top_5_factors = df["factor_grouped"].value_counts().nlargest(6).index.tolist()
if "All Other Factors" in top_5_factors: top_5_factors.remove("All Other Factors")

plt.figure(figsize=(14, 8))
ax = sns.barplot(
    data=df[df["factor_grouped"].isin(top_5_factors)],
    x="borough",
    y="severity_index",
    hue="factor_grouped",
    estimator="mean",
    palette="Set2",
    edgecolor=".3"
)

plt.title("Leading Causes: Mean Severity Index by Borough and Factor", fontsize=16, pad=20)
plt.ylabel("Mean Severity Index")
plt.legend(title="Contributing Factor", bbox_to_anchor=(1.05, 1), loc='upper left')
for container in ax.containers:
    ax.bar_label(container, fmt='%.1f', padding=3, fontsize=9)
sns.despine()
plt.tight_layout()
plt.show()


#------Multivariate Analysis 3: Geospatial Impact Mapping------####
# Objective: Study trends and spatial impact of crashes
# Filtering for valid coordinates and high-impact crashes for clarity
geo_df = df[df["latitude"].notnull() & (df["latitude"] != 0) & (df["severity_index"] > 0)]

plt.figure(figsize=(12, 10))
scatter = plt.scatter(
    geo_df["longitude"], geo_df["latitude"], 
    c=geo_df["severity_index"], cmap="flare", 
    alpha=0.5, s=geo_df["severity_index"] * 10
)
plt.colorbar(scatter, label='Severity Index')
plt.title("Spatial Impact: Crash Severity Across NYC (2022)", fontsize=16)
plt.xlabel("Longitude")
plt.ylabel("Latitude")
sns.despine()
plt.show()

#%%
###------Distribution & Outlier Analysis------####

import scipy.stats as stats

num_analysis_cols = [
    "total_injured",
    "total_killed",
    "severity_index"
]

#-----------------------------------
# 1. Boxplots (Outlier Detection)
#-----------------------------------
plt.figure(figsize=(18, 8))
for i, col in enumerate(num_analysis_cols):
    plt.subplot(1, 3, i+1)
    # Violin plots combine KDE (distribution shape) and Boxplots (summary stats)
    sns.violinplot(y=df[col], color="#AED6F1", inner="quartile")
    # Overlaying a jittered stripplot helps visualize the actual density of observations
    sns.stripplot(y=df[col], color="#2E86C1", alpha=0.3, size=3, jitter=True)
    plt.title(f"Distribution & Outliers: {col}", fontsize=14, pad=15, weight='bold')
    plt.ylabel("Scale / Value")
    sns.despine()
plt.tight_layout()
plt.show()


#-----------------------------------
# 2. QQ Plots (Normality Visual)
#-----------------------------------
plt.figure(figsize=(18, 6))
for i, col in enumerate(num_analysis_cols):
    ax = plt.subplot(1, 3, i+1)
    stats.probplot(df[col], dist="norm", plot=ax)
    # Professional styling for probability plots
    ax.get_lines()[0].set_markerfacecolor('#2E86C1')
    ax.get_lines()[0].set_alpha(0.4)
    ax.get_lines()[1].set_color('#C0392B')
    ax.get_lines()[1].set_linewidth(2.5)
    plt.title(f"Probability Plot (QQ): {col}", fontsize=14, pad=15, weight='bold')
    sns.despine()
plt.tight_layout()
plt.show()


#-----------------------------------
# 3. Skewness & Kurtosis
#-----------------------------------
print("\n" + "="*45)
print(f"{'Feature':<20} | {'Skewness':>8} | {'Kurtosis':>8}")
print("-" * 45)
for col in num_analysis_cols:
    skew = df[col].skew()
    kurt = df[col].kurtosis()
    print(f"{col:<20} | {skew:>8.2f} | {kurt:>8.2f}")
print("="*45)


#-----------------------------------
# 4. Shapiro Test (sampled)
#-----------------------------------
print("\nShapiro-Wilk Normality Test (N=5000 Sample):")
print("-" * 48)
for col in num_analysis_cols:
    sample = df[col].dropna().sample(5000, random_state=42)
    stat, p = stats.shapiro(sample)
    status = "Non-Normal" if p < 0.05 else "Normal"
    print(f"{col:<20} → p-val: {p:>8.5f} | Result: {status}")
print("-" * 48)
# %%
#%%
###------Correlation Analysis (Spearman)------####

corr_cols = [
    "total_injured",
    "total_killed",
    "number_of_cyclist_injured",
    "number_of_cyclist_killed",
    "number_of_motorist_injured",
    "number_of_motorist_killed",
    "severity_index",
    "crash_hour"
]

corr_matrix = df[corr_cols].corr(method="spearman")

plt.figure(figsize=(10,8))

sns.heatmap(
    corr_matrix,
    annot=True,
    fmt=".2f",
    cmap="coolwarm",
    center=0,
    linewidths=0.5,
    cbar_kws={"label": "Spearman Correlation"}
)

plt.title("Correlation Matrix (Spearman) - Crash Severity Relationships", pad=20)
plt.tight_layout()
plt.show()

#%%
###------Statistical Testing (Kruskal-Wallis)------####

from scipy.stats import kruskal

#-----------------------------------
# Helper function
#-----------------------------------
def kruskal_test(df, group_col, value_col):
    groups = [
        group[value_col].dropna().values
        for name, group in df.groupby(group_col)
    ]
    
    stat, p = kruskal(*groups)
    
    print(f"\nKruskal-Wallis Test → {value_col} by {group_col}")
    print(f"Statistic: {stat:.4f}")
    print(f"P-value: {p:.6f}")
    
    if p < 0.05:
        print("Result: Significant differences between groups")
    else:
        print("Result: No significant difference")


#-----------------------------------
# 1. Injuries by Borough
#-----------------------------------
kruskal_test(df, "borough", "total_injured")


#-----------------------------------
# 2. Severity by Contributing Factor
#-----------------------------------
kruskal_test(df, "factor_grouped", "severity_index")


#-----------------------------------
# 3. Severity by Time of Day
#-----------------------------------
kruskal_test(df, "time_of_day", "severity_index")

#%% 
###------ PCA: Crash Severity Structure Analysis (Enhanced Version) ------###

from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA


#-----------------------------------
# 1. Feature Selection
#-----------------------------------
pca_cols = [
    "number_of_cyclist_injured",
    "number_of_cyclist_killed",
    "number_of_motorist_injured",
    "number_of_motorist_killed",
    "total_injured",
    "total_killed"
]

X = df[pca_cols].fillna(0)

#-----------------------------------
# 2. Standardization
#-----------------------------------
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

#-----------------------------------
# 3. PCA Fit
#-----------------------------------
pca = PCA()
X_pca = pca.fit_transform(X_scaled)

explained_var = pca.explained_variance_ratio_
cum_var = np.cumsum(explained_var)

pca_df = pd.DataFrame(
    X_pca,
    columns=[f"PC{i+1}" for i in range(X_pca.shape[1])]
)

#-----------------------------------
# 4. Variance Explained Plot (Clean + Professional)
#-----------------------------------
n_components_90 = np.argmax(cum_var >= 0.90) + 1

plt.figure(figsize=(11, 6))

# Bar plot (individual variance)
sns.barplot(
    x=[f"PC{i+1}" for i in range(len(explained_var))],
    y=explained_var,
    color="#2E86C1",
    edgecolor="black"
)

# Cumulative line
plt.plot(
    cum_var,
    marker="o",
    linewidth=2.5,
    color="#E74C3C",
    label="Cumulative Variance"
)

# Threshold reference
plt.axhline(0.90, linestyle="--", color="green", linewidth=1.5, label="90% Threshold")
plt.axvline(n_components_90 - 1, linestyle=":", color="black", label=f"{n_components_90} PCs")

plt.title("PCA Explained Variance Structure", pad=20)
plt.ylabel("Variance Explained")
plt.xlabel("Principal Components")
plt.legend()
sns.despine()
plt.tight_layout()
plt.show()

#-----------------------------------
# 5. Loadings Heatmap (Interpretability Layer)
#-----------------------------------
loadings = pd.DataFrame(
    pca.components_.T,
    columns=[f"PC{i+1}" for i in range(len(pca_cols))],
    index=pca_cols
)

plt.figure(figsize=(10, 6))

sns.heatmap(
    loadings,
    annot=True,
    cmap="coolwarm",
    center=0,
    linewidths=0.6,
    cbar_kws={"label": "Feature Contribution"}
)

plt.title("PCA Loadings (Feature Influence per Component)", pad=20)
plt.tight_layout()
plt.show()

#-----------------------------------
# 6. PCA Projection (Structure View)
#-----------------------------------
plt.figure(figsize=(10, 7))

sns.scatterplot(
    x=X_pca[:, 0],
    y=X_pca[:, 1],
    alpha=0.4,
    s=30,
    color="#2E86C1",
    edgecolor=None
)

plt.title("Crash Severity Structure (PCA Projection)", pad=20)
plt.xlabel("Principal Component 1")
plt.ylabel("Principal Component 2")
sns.despine()
plt.tight_layout()
plt.show()

#-----------------------------------
# 7. PCA Summary Output
#-----------------------------------
print("\nExplained Variance per Component:")
for i, v in enumerate(explained_var):
    print(f"PC{i+1}: {v:.4f}")

print(f"\nCumulative Variance (PC1–PC{n_components_90}): {cum_var[n_components_90-1]:.4f}")

# %%
#%%
##########------INTERATIVE PHASE---------########

###------ INTERACTIVE PCA (Plotly) ------###

import plotly.express as px

# Build plotting dataframe
pca_plot_df = pca_df.copy()

# Attach metadata for interpretation
pca_plot_df["severity_index"] = df["severity_index"].values
pca_plot_df["borough"] = df["borough"].astype(str).values
pca_plot_df["factor"] = df["factor_grouped"].astype(str).values
pca_plot_df["fatal_crash"] = df["fatal_crash"].values

#-----------------------------------
# PCA Interactive Scatter
#-----------------------------------
fig = px.scatter(
    pca_plot_df,
    x="PC1",
    y="PC2",
    color="severity_index",
    size="severity_index",
    hover_data=[
        "borough",
        "factor",
        "fatal_crash",
        "severity_index"
    ],
    color_continuous_scale="Viridis",
    title="Interactive PCA: Crash Severity Structure (NYC 2022)"
)

fig.update_traces(marker=dict(opacity=0.6, line=dict(width=0.3, color="black")))

fig.update_layout(
    template="plotly_white",
    title_x=0.5,
    height=700
)

fig.show()

###------ INTERACTIVE TIME ANALYSIS ------###

hour_df = df.groupby("crash_hour", as_index=False).agg({
    "total_injured": "mean",
    "severity_index": "mean",
    "fatal_crash": "mean"
})

fig = px.line(
    hour_df,
    x="crash_hour",
    y="total_injured",
    markers=True,
    title="Interactive: Average Injuries by Hour of Day"
)

fig.update_traces(line=dict(width=3))
fig.update_layout(template="plotly_white", title_x=0.5)

fig.show()

###------ INTERACTIVE BOROUGH COMPARISON ------###

fig = px.box(
    df,
    x="borough",
    y="severity_index",
    color="borough",
    title="Severity Distribution by Borough (Interactive)"
)

fig.update_layout(template="plotly_white", title_x=0.5)
fig.show()

#%%
df.to_pickle("clean_df.pkl")


#########---------END OF PHASE I and II--------#################
#%%
#-------APP PHASE------######

import dash
from dash import dcc, html, Input, Output, State
import plotly.express as px
import pandas as pd
import dash_bootstrap_components as dbc
import os

#----------------------------------------------------
# LOAD DATA (replace with your df pipeline output)
#----------------------------------------------------
df = pd.read_pickle("clean_df.pkl")  # recommended for Dash apps

#----------------------------------------------------
# APP INIT
#----------------------------------------------------
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.FLATLY])
app.title = "NYC Crash Analytics"

#----------------------------------------------------
# GLOBAL FILTER PANEL (shared across all tabs)
#----------------------------------------------------
def filter_panel():
    return dbc.Card([
        dbc.CardHeader(html.H5("Global Filters", className="mb-0")),
        dbc.CardBody([
            html.Label("Select Borough", className="small text-muted"),
            dcc.Dropdown(
                id="borough-filter",
                options=[{"label": b, "value": b} for b in sorted(df["borough"].dropna().unique()) if b != "unknown"],
                placeholder="All Boroughs", className="mb-3"
            ),
            html.Label("Time of Day", className="small text-muted"),
            dcc.Dropdown(
                id="time-filter",
                options=[{"label": t, "value": t} for t in ["Morning", "Afternoon", "Evening", "Night"]],
                placeholder="All Times", className="mb-3"
            ),
            html.Label("Minimum Severity Index", className="small text-muted"),
            dcc.Slider(
                id="severity-filter",
                min=0, max=10, step=1, value=0,
                marks={i: str(i) for i in range(0, 11, 2)},
                tooltip={"placement": "bottom", "always_visible": False}
            ),
        ])
    ], className="shadow-sm sticky-top")

#----------------------------------------------------
# APPLY FILTER FUNCTION
#----------------------------------------------------
def apply_filters(df, filters):
    dff = df.copy()

    if filters.get("borough"):
        dff = dff[dff["borough"] == filters["borough"]]

    if filters.get("time_of_day"):
        dff = dff[dff["time_of_day"] == filters["time_of_day"]]

    if filters.get("severity_min") is not None:
        dff = dff[dff["severity_index"] >= filters["severity_min"]]

    return dff

#----------------------------------------------------
# GLOBAL FILTER STORE
#----------------------------------------------------
app.layout = dbc.Container([

    dcc.Store(
        id="global-filters",
        storage_type="session",
        data={
            "borough": None,
            "time_of_day": None,
            "severity_min": 0
        }
    ),

    dbc.NavbarSimple(
        brand="NYC Motor Vehicle Crash Analytics",
        brand_href="#",
        color="primary",
        dark=True,
        className="mb-4 shadow-sm",
    ),

    dbc.Row([
        # Sidebar for Global Filters
        dbc.Col([
            html.Div(id="filter-container", children=filter_panel()),
        ], width=12, md=3),

        # Main Content Area
        dbc.Col([
            dbc.Tabs(id="tabs", active_tab="overview", children=[
                dbc.Tab(label="Overview", tab_id="overview"),
                dbc.Tab(label="Temporal Analysis", tab_id="temporal"),
                dbc.Tab(label="Risk Drivers", tab_id="drivers"),
                dbc.Tab(label="Spatial Hotspots", tab_id="spatial"),
            ], className="mb-3"),
            html.Div(id="tab-content")
        ], width=12, md=9),
    ])
], fluid=True)

#----------------------------------------------------
# TAB ROUTING
#----------------------------------------------------
@app.callback(
    Output("tab-content", "children"),
    Input("tabs", "active_tab"),
    Input("global-filters", "data")
)
def render_tab(tab, filters):

    dff = apply_filters(df, filters)

    # Shared chart styling
    template = "plotly_white"

    #---------------- OVERVIEW ----------------#
    if tab == "overview":
        # KPI Row
        kpi_row = dbc.Row([
            dbc.Col(dbc.Card(dbc.CardBody([html.H6("Total Crashes", className="text-muted"), html.H3(f"{len(dff):,}")]), className="text-center shadow-sm border-0"), width=4),
            dbc.Col(dbc.Card(dbc.CardBody([html.H6("Total Injured", className="text-muted"), html.H3(f"{dff['total_injured'].sum():,}", className="text-info")]), className="text-center shadow-sm border-0"), width=4),
            dbc.Col(dbc.Card(dbc.CardBody([html.H6("Total Fatalities", className="text-muted"), html.H3(f"{dff['total_killed'].sum():,}", className="text-danger")]), className="text-center shadow-sm border-0"), width=4),
        ], className="mb-4")

        fig = px.histogram(dff, x="month", title="Monthly Crash Volume Trend", 
                           template=template, color_discrete_sequence=['#2E86C1'])
        fig.update_layout(xaxis_title="", yaxis_title="Number of Incidents")

        return html.Div([
            kpi_row,
            dbc.Card(dbc.CardBody(dcc.Graph(figure=fig)), className="shadow-sm border-0")
        ])

    #---------------- TEMPORAL ----------------#
    elif tab == "temporal":
        # Average Injuries by Hour
        hourly_avg = dff.groupby("crash_hour")["total_injured"].mean().reset_index()
        fig = px.line(hourly_avg, x="crash_hour", y="total_injured", markers=True,
                      title="Diurnal Risk Pattern: Mean Injuries by Hour", template=template)
        fig.update_traces(line_width=3, marker=dict(size=10))
        fig.update_layout(xaxis=dict(tickmode='linear', tick0=0, dtick=2))

        return dbc.Card(dbc.CardBody(dcc.Graph(figure=fig)), className="shadow-sm border-0")

    #---------------- DRIVERS ----------------#
    elif tab == "drivers":
        # Severity Index by Factor
        driver_data = dff.groupby("factor_grouped")["severity_index"].mean().sort_values().reset_index()
        fig = px.bar(driver_data, x="severity_index", y="factor_grouped", 
                     orientation="h", title="Top Risk Drivers (Mean Severity Index)",
                     color="severity_index", color_continuous_scale="Reds", template=template)
        fig.update_layout(yaxis_title="", coloraxis_showscale=False)

        return dbc.Card(dbc.CardBody(dcc.Graph(figure=fig)), className="shadow-sm border-0")

    #---------------- SPATIAL ----------------#
    elif tab == "spatial":
        # Filter out bad coordinates for mapping
        geo_dff = dff[dff["latitude"].notnull() & (dff["latitude"] != 0)]
        
        # Using Mapbox Density plot for high-impact visualization
        fig = px.density_mapbox(
            geo_dff, lat='latitude', lon='longitude', z='severity_index', radius=10,
            center=dict(lat=40.7128, lon=-74.0060), zoom=9,
            mapbox_style="carto-positron", 
            title="NYC Crash Hotspots (Severity Weighted Density)",
            template=template
        )
        fig.update_layout(margin={"r":0,"t":40,"l":0,"b":0})

        return dbc.Card(dbc.CardBody(dcc.Graph(figure=fig)), className="shadow-sm border-0")

#----------------------------------------------------
# GLOBAL FILTER UPDATE CALLBACK
#----------------------------------------------------
@app.callback(
    Output("global-filters", "data"),
    Input("borough-filter", "value"),
    Input("time-filter", "value"),
    Input("severity-filter", "value"),
    State("global-filters", "data")
)
def update_filters(borough, time, severity, current):

    current = current or {}

    current["borough"] = borough
    current["time_of_day"] = time
    current["severity_min"] = severity

    return current

#----------------------------------------------------
# RUN APP
#----------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True, port=8080, use_reloader=False)


#if __name__ == "__main__":
#    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)), debug=False)  # use_reloader=False to prevent double callbacks in Jupyter
# %%
