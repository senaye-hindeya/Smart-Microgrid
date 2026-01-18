Commercial Building Energy Management (CBEM) via Reinforcement Learning

This project implements a Deep Reinforcement Learning (DRL) agent designed to minimize operational energy costs for large-scale commercial buildings in Los Angeles. The system optimizes the interaction between the power grid and Battery Energy Storage Systems (BESS) using high-resolution real-world data.

🎯 Project Objective

The primary goal is to leverage Peak Shaving and Load Shifting to reduce Demand Charges and Time-of-Use (TOU) costs in the Southern California Edison (SCE) or LADWP service areas.

🏗️ Project Blueprint

Environment: A custom Gymnasium-based environment simulating building thermodynamics and grid constraints.

Agent: A Deep Q-Network (DQN) agent that learns to predict peak demand windows and discharge energy strategically.

Optimization: Penalization for grid reliance during "On-Peak" hours (4 PM - 9 PM) and rewards for energy arbitrage.

🧪 Methodology

The project follows a "Sense-Think-Act" loop within a Markov Decision Process (MDP):

Observation Space: The agent receives a state vector at each time step (1 hour) including:

Current_Load: Building demand in kW.

Electricity_Price: Current TOU rate ($/kWh).

State_of_Charge (SoC): Battery percentage (0.2 to 0.9 to protect battery health).

Hour_of_Day: Encoded as a sine/cosine wave to capture temporal patterns.

Action Space: Discrete actions representing the BESS behavior:

0: Charge (from grid)

1: Discharge (to building)

2: Hold (idle)

Reward Function: * $R = -(Cost_{energy} + Cost_{demand\_penalty} + \lambda \cdot Battery_{wear})$

The agent is incentivized to minimize the negative reward, effectively maximizing savings while respecting physical battery limits.

📂 Datasets & Data Processing

The simulation is grounded in high-fidelity datasets to ensure real-world applicability:

Load Profiles: 8,760 hours of 15-minute interval data from OpenEI (Commercial/Large Office category) localized for Los Angeles.

Utility Tariffs: Real-world SCE TOU-8-D pricing, including summer/winter seasonal shifts and demand charge tiering.

Processing Pipeline:

Normalization: Min-Max scaling of load data to a [0, 1] range for faster neural network convergence.

Feature Engineering: Conversion of timestamps into cyclical temporal features (Hour, Day of Week, Month).

Data Augmentation: Introduction of Gaussian noise (5-10%) during training to simulate sensor inaccuracy and load volatility, ensuring the agent is robust to real-world fluctuations.

📊 Performance Results (LA Commercial Context)

Based on annual simulation using the 8,760-hour processed dataset:

Metric

Baseline (Unoptimized)

RL Optimized

Improvement

Annual Energy Spend

$1,122,890.82

$957,542.17

**$165,348.65 Saved**

Avg. Hourly Cost

$128.18

$109.30

14.7% Reduction

Peak Demand (kW)

1,450 kW

1,180 kW

18.6% Reduction

🖥️ Dashboard Features

Energy Flow Visualizer: Real-time monitoring of Grid vs. Battery contribution.

State of Charge (SoC) Gauge: Visualizes battery health and remaining capacity.

Financial Impact Tracker: Live calculation of "Dollars Saved" vs. the Baseline.

Policy Heatmap: Displays the agent's learned strategy across different times and seasons.

⚙️ Requirements & Installation

Python 3.9+

Gymnasium, Stable-Baselines3, PyTorch

Pandas, NumPy, Matplotlib

# Clone the repository
git clone [https://github.com/your-repo/commercial-rl-energy.git](https://github.com/your-repo/commercial-rl-energy.git)

# Install dependencies
pip install -r requirements.txt

# Run the training loop
python train_agent.py


Note: Results are based on typical commercial load profiles in the Los Angeles basin.