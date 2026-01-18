import pandas as pd
import matplotlib.pyplot as plt

# Load the file you found
file_path = "/data/raw/RefBldgHospitalNew2004_7.1_5.0_3B_USA_CA_LOS_ANGELES.csv"

# Read the data
# Note: These files usually have a header row. 
# We look for 'Electricity:Facility [J]' which is total building power in Joules.
df = pd.read_csv(file_path)

# 1. Conversion: Joules to kWh (1 kWh = 3,600,000 Joules)
if 'Electricity:Facility [J]' in df.columns:
    df['load_kwh'] = df['Electricity:Facility [J]'] / 3600000
    
    # 2. Visualize the first week of January
    plt.figure(figsize=(12, 5))
    plt.plot(df['load_kwh'][:168], label='Hospital Load (LA)') # 168 hours = 1 week
    plt.title("First Week of Hospital Load in Los Angeles (kWh)")
    plt.xlabel("Hours of the Year")
    plt.ylabel("Electricity Usage (kWh)")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.show()
    
    print("Successfully loaded!")
    print(f"Peak Hourly Load: {df['load_kwh'].max():.2f} kWh")
    print(f"Average Hourly Load: {df['load_kwh'].mean():.2f} kWh")
else:
    print("Column 'Electricity:Facility [J]' not found. Check the CSV headers.")
    print("Available columns:", df.columns.tolist()[:10]) # Print first 10