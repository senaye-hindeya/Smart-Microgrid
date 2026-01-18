
from stable_baselines3 import PPO

def create_ppo_model(env):
    """Initializes the PPO algorithm with a Multi-Layer Perceptron policy."""
    return PPO("MlpPolicy", env, verbose=1, learning_rate=1e-4)