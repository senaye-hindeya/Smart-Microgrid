import pandas as pd
import numpy as np
import os

def run_optimization():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    input_path = os.path.join(project_root, 'data', 'processed', 'hospital_data.csv')
    output_path = os.path.join(project_root, 'data', 'processed', 'optimization_results.csv')

    if not os.path.exists(input_path):
        return

    df = pd.read_csv(input_path)
    
    # --- BATTERY SPECS ---
    BATTERY_CAP = 2000.0 
    MAX_RATE = 500.0      # Moderate rate to protect battery health
    EFFICIENCY = 0.95     # 5% loss per charge cycle
    
    current_soc = BATTERY_CAP * 0.5
    soc_history, costs_with, costs_without = [], [], []
    
    # Calculate daily price statistics to find "True" cheap/expensive hours
    avg_price = df['grid_price'].mean()
    high_threshold = df['grid_price'].quantile(0.80) # Top 20%
    low_threshold = df['grid_price'].quantile(0.20)  # Bottom 20%

    for _, row in df.iterrows():
        price = row['grid_price']
        demand = row['demand']
        solar = row['solar_gen']
        net_load = demand - solar
        action = 0 
        
        # 1. PRIORITY: Capture Solar (Free Energy)
        if solar > demand:
            excess = solar - demand
            action = min(MAX_RATE, excess, BATTERY_CAP - current_soc)
            
        # 2. DISCHARGE: Only when price is high AND we have load to cover
        elif price >= high_threshold and current_soc > (BATTERY_CAP * 0.1):
            # Only discharge if we are actually offsetting expensive grid power
            action = -min(MAX_RATE, net_load, current_soc - (BATTERY_CAP * 0.1))
            
        # 3. CHARGE: Only when price is exceptionally low
        elif price <= low_threshold and current_soc < (BATTERY_CAP * 0.8):
            action = min(MAX_RATE, BATTERY_CAP - current_soc)

        # Apply action
        if action > 0:
            current_soc += action * EFFICIENCY
        else:
            current_soc += action 
            
        current_soc = max(0, min(BATTERY_CAP, current_soc))
        
        costs_with.append(max(0, net_load + action) * price)
        costs_without.append(max(0, net_load) * price)
        soc_history.append(current_soc)

    total_savings = sum(costs_without) - sum(costs_with)
    reduction = (total_savings / sum(costs_without)) * 100 if sum(costs_without) > 0 else 0
    
    print("\n" + "="*35)
    print("      BALANCED OPTIMIZER RESULTS    ")
    print("="*35)
    print(f"Total Annual Savings: ${total_savings:,.2f}")
    print(f"Reduction in Bill:    {reduction:.2f}%")
    print(f"Avg Battery SOC:      {np.mean(soc_history):.1f} kWh")
    print(f"Final SOC:            {current_soc:.1f} kWh")
    print("="*35)

    df['battery_soc'] = soc_history
    df.to_csv(output_path, index=False)

if __name__ == "__main__":
    run_optimization()