import pandas as pd
import os

# 1. Configuration
data_path = 'Marketing ROI & Budget Reallocation (Attribution + Regression)/' 
os.makedirs('data', exist_ok=True)

# 1. Load Data
sessions = pd.read_csv(data_path + 'sessions.csv')
orders = pd.read_csv(data_path + 'orders.csv')
ad_spend = pd.read_csv(data_path + 'ad_spend_daily.csv')

# 2. CLEAN DATA FIRST
for df in [sessions, orders, ad_spend]:
    if 'channel' in df.columns:
        df['channel'] = df['channel'].str.lower().str.strip()

# 3. ATTRIBUTION LOGIC (Merge Sessions + Orders)
# This creates the attributed data required for your fact_channel_daily.csv
df_attributed = sessions.merge(orders, on='session_id', how='left')
df_attributed['attributed_orders'] = df_attributed['order_id'].notnull().astype(int)
df_attributed['attributed_revenue'] = df_attributed['net_amount'].fillna(0)

# Aggregate attribution to date/channel level
attr_daily = df_attributed.groupby(['session_ts', 'channel']).agg({
    'attributed_orders': 'sum',
    'attributed_revenue': 'sum'
}).reset_index().rename(columns={'session_ts': 'date'})

# Ensure date format is consistent
attr_daily['date'] = pd.to_datetime(attr_daily['date']).dt.date
ad_spend['date'] = pd.to_datetime(ad_spend['date']).dt.date

# Merge attribution with ad_spend
df_final = pd.merge(ad_spend, attr_daily, on=['date', 'channel'], how='left').fillna(0)

# 4. Save All Curated Datasets
sessions.to_csv('data/fact_sessions.csv', index=False)
orders.to_csv('data/fact_orders.csv', index=False)
ad_spend.to_csv('data/fact_campaign_daily.csv', index=False)

# 5. Create and Save fact_channel_daily.csv
fact_channel_daily = df_final.groupby(['date', 'channel']).agg({
    'spend': 'sum',
    'attributed_orders': 'sum',
    'attributed_revenue': 'sum'
}).reset_index()

fact_channel_daily.to_csv('data/fact_channel_daily.csv', index=False)

print("ETL success: All 4 clean files have been saved to the 'data' folder!")