# import pandas as pd
# import numpy as np
# import os
# import re

# def prepare_data():
#     """
#     Combines Renewable.ninja and OpenEI data, fixing OpenEI's 
#     non-standard timestamp formats and Pandas merge syntax.
#     """
#     input_dir = os.path.join('data', 'raw')
#     output_dir = os.path.join('data', 'processed')
#     os.makedirs(output_dir, exist_ok=True)

#     print(f"🔄 Processing raw datasets from {input_dir}...")

#     try:
#         # 1. LOAD DATASETS
#         # Check if files exist first
#         required_files = ['ninja_pv.csv', 'ninja_wind.csv', 'openei_demand_USA_CA_LOS_ANGELES.csv']
#         for f in required_files:
#             if not os.path.exists(os.path.join(input_dir, f)):
#                 raise FileNotFoundError(f"Missing required file: {f}")

#         pv = pd.read_csv(os.path.join(input_dir, 'ninja_pv.csv'), skiprows=3)
#         wind = pd.read_csv(os.path.join(input_dir, 'ninja_wind.csv'), skiprows=3)
#         demand = pd.read_csv(os.path.join(input_dir, 'openei_demand_USA_CA_LOS_ANGELES.csv'))

#         # 2. STANDARDIZE NINJA TIMESTAMPS
#         pv['timestamp'] = pd.to_datetime(pv['local_time'])
#         wind['timestamp'] = pd.to_datetime(wind['local_time'])
        
#         # Get the year from Ninja data to apply to OpenEI
#         target_year = pv['timestamp'].dt.year.iloc[0]

#         # 3. FIX OPEN-EI TIMESTAMPS
#         def parse_openei_time(ts_str):
#             ts_str = str(ts_str).strip()
#             # Handle the '24:00' quirk
#             if "24:00" in ts_str:
#                 ts_str = ts_str.replace("24:00", "00:00")
            
#             # Extract month/day (handles "01/01" or "Jan 1")
#             match = re.search(r'(\d{1,2})/(\d{1,2})', ts_str)
#             if match:
#                 month, day = match.groups()
#                 time_part = ts_str.split()[-1]
#                 return f"{target_year}-{month}-{day} {time_part}"
#             return ts_str

#         demand['timestamp_str'] = demand.iloc[:, 0].apply(parse_openei_time)
#         demand['timestamp'] = pd.to_datetime(demand['timestamp_str'])

#         # 4. MERGE DATA
#         # FIXED: suffixes must be a tuple ('_pv', '_wind')
#         df = pd.merge(
#             pv[['timestamp', 'electricity']], 
#             wind[['timestamp', 'electricity']], 
#             on='timestamp', 
#             suffixes=('_pv', '_wind')
#         )
        
#         # Identify demand column (usually contains 'Electricity' or 'Load')
#         demand_cols = [col for col in demand.columns if 'Electricity' in col or 'Load' in col]
#         if not demand_cols:
#             # Fallback to the second column if name matching fails
#             demand_col = demand.columns[1]
#         else:
#             demand_col = demand_cols[0]
        
#         # Align by index for the length of the generation data
#         df['demand'] = demand[demand_col].values[:len(df)]

#         # 5. RENAME & GRID PRICE
#         df = df.rename(columns={
#             'electricity_pv': 'solar_gen',
#             'electricity_wind': 'wind_gen'
#         })
#         df['hour'] = df['timestamp'].dt.hour
#         # Simple Peak/Off-Peak pricing model
#         df['grid_price'] = df['hour'].apply(lambda x: 0.15 if (8 <= x <= 20) else 0.08)

#         # 6. SAVE
#         final_df = df[['timestamp', 'solar_gen', 'wind_gen', 'demand', 'grid_price']]
#         output_path = os.path.join(output_dir, 'hospital_data.csv')
#         final_df.to_csv(output_path, index=False)
        
#         print(f"✅ Success! Aligned {len(final_df)} rows for year {target_year}.")
#         print(f"Saved to: {output_path}")

#     except Exception as e:
#         print(f"❌ Error during processing: {e}")

# if __name__ == "__main__":
#     prepare_data()

import pandas as pd
import numpy as np
import os
import re

def prepare_data():
    """
    Combines Renewable.ninja and OpenEI data for LA, California.
    Normalizes all years to ensure a full 8760-hour alignment.
    """
    input_dir = os.path.join('data', 'raw')
    output_dir = os.path.join('data', 'processed')
    os.makedirs(output_dir, exist_ok=True)

    # Updated filename based on your local file
    demand_file = 'openei_demand_USA_CA_LOS_ANGELES.csv'

    print(f"🔄 Processing raw datasets from {input_dir}...")

    try:
        # 1. LOAD DATASETS
        required_files = ['ninja_pv.csv', 'ninja_wind.csv', demand_file]
        for f in required_files:
            if not os.path.exists(os.path.join(input_dir, f)):
                raise FileNotFoundError(f"Missing required file: {f}")

        # Load Ninja data (skip metadata rows)
        pv = pd.read_csv(os.path.join(input_dir, 'ninja_pv.csv'), skiprows=3)
        wind = pd.read_csv(os.path.join(input_dir, 'ninja_wind.csv'), skiprows=3)
        demand = pd.read_csv(os.path.join(input_dir, demand_file))

        # 2. STANDARDIZE NINJA TIMESTAMPS
        # We extract the Month, Day, and Hour, then force them into a single reference year (2019)
        pv['temp_ts'] = pd.to_datetime(pv['local_time'])
        wind['temp_ts'] = pd.to_datetime(wind['local_time'])
        
        def normalize_to_2019(df, ts_col):
            """Forces all timestamps to be in the year 2019 for alignment."""
            return pd.to_datetime({
                'year': 2019,
                'month': df[ts_col].dt.month,
                'day': df[ts_col].dt.day,
                'hour': df[ts_col].dt.hour
            })

        pv['timestamp'] = normalize_to_2019(pv, 'temp_ts')
        wind['timestamp'] = normalize_to_2019(wind, 'temp_ts')

        # 3. FIX OPEN-EI TIMESTAMPS
        # OpenEI data often uses "01/01 01:00:00" format without a year
        def parse_openei_to_2019(ts_str):
            ts_str = str(ts_str).strip()
            # Handle the 24:00:00 quirk (convert to 00:00 of the next day)
            is_24 = False
            if "24:00" in ts_str:
                ts_str = ts_str.replace("24:00", "00:00")
                is_24 = True
            
            # Extract Month/Day
            match = re.search(r'(\d{1,2})/(\d{1,2})', ts_str)
            if match:
                month, day = map(int, match.groups())
                time_part = ts_str.split()[-1]
                hour = int(time_part.split(':')[0])
                
                dt = pd.Timestamp(year=2019, month=month, day=day, hour=hour)
                if is_24:
                    dt = dt + pd.Timedelta(days=1)
                return dt
            return pd.to_datetime(ts_str)

        demand['timestamp'] = demand.iloc[:, 0].apply(parse_openei_to_2019)
        
        # Determine which column is the actual demand (kW/kWh)
        demand_cols = [col for col in demand.columns if any(x in col for x in ['Electricity', 'Load', 'kW'])]
        demand_col = demand_cols[0] if demand_cols else demand.columns[1]

        # 4. MERGE DATA
        # Now that everything is forced to 2019, the merge will capture all 8760 hours
        df_gen = pd.merge(
            pv[['timestamp', 'electricity']], 
            wind[['timestamp', 'electricity']], 
            on='timestamp', 
            suffixes=('_pv', '_wind')
        )

        final_df = pd.merge(
            df_gen,
            demand[['timestamp', demand_col]],
            on='timestamp',
            how='inner'
        )

        # 5. RENAME & FEATURE ENGINEERING
        final_df = final_df.rename(columns={
            'electricity_pv': 'solar_gen',
            'electricity_wind': 'wind_gen',
            demand_col: 'demand'
        })
        
        # Sort by time to ensure chronological order
        final_df = final_df.sort_values('timestamp').reset_index(drop=True)
        
        # Grid Pricing Logic
        final_df['hour'] = final_df['timestamp'].dt.hour
        final_df['grid_price'] = final_df['hour'].apply(lambda x: 0.15 if (8 <= x <= 20) else 0.08)

        # 6. SAVE
        output_cols = ['timestamp', 'solar_gen', 'wind_gen', 'demand', 'grid_price']
        output_path = os.path.join(output_dir, 'hospital_data.csv')
        
        # Remove any duplicates that might have occurred from the 24:00 rollover
        final_df = final_df.drop_duplicates(subset=['timestamp'])
        
        final_df[output_cols].to_csv(output_path, index=False)
        
        print(f"✅ Success! Aligned {len(final_df)} hours for Los Angeles.")
        print(f"Saved to: {output_path}")

    except Exception as e:
        print(f"❌ Error during processing: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    prepare_data()