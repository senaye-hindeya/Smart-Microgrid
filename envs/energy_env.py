import gymnasium as gym
from gymnasium import spaces
import pandas as pd
import numpy as np

class HospitalEnergyEnv(gym.Env):
    def __init__(self, file_path="/data/raw/RefBldgHospitalNew2004_7.1_5.0_3B_USA_CA_LOS_ANGELES.csv"):
        super(HospitalEnergyEnv, self).__init__()
        self.df = pd.read_csv(file_path)
        self.action_space = spaces.Box(low=-1, high=1, shape=(1,), dtype=np.float32)
        self.observation_space = spaces.Box(low=0, high=1000, shape=(4,), dtype=np.float32)
        
        self.max_battery_capacity = 100.0 # kWh
        self.current_step = 0
        self.battery_soc = 50.0 

    def _get_obs(self):
        row = self.df.iloc[self.current_step % len(self.df)]
        return np.array([row['load'], row['solar'], row['price'], self.battery_soc], dtype=np.float32)

    def step(self, action):
        # Action is normalized -1 to 1; convert to kWh
        energy_change = action[0] * 10.0 
        
        # Update State of Charge (SoC)
        old_soc = self.battery_soc
        self.battery_soc = np.clip(self.battery_soc + energy_change, 0, self.max_battery_capacity)
        
        # Calculate Reward (The core logic)
        obs = self._get_obs()
        load, solar, price, _ = obs
        
        # Net energy drawn from grid
        grid_draw = load - solar + (self.battery_soc - old_soc)
        
        # 1. Cost Penalty (Negative of money spent)
        cost = grid_draw * price
        
        # 2. Peak Demand Penalty (Extra punishment for high draw)
        peak_penalty = 0
        if grid_draw > 500: # Threshold for LA Hospital peak
            peak_penalty = (grid_draw - 500) * 2.0
            
        # 3. Battery Longevity (Small penalty for rapid cycling)
        cycling_penalty = abs(action[0]) * 0.05
        
        reward = -(cost + peak_penalty + cycling_penalty)
        
        self.current_step += 1
        return obs, reward, self.current_step >= len(self.df), False, {}
