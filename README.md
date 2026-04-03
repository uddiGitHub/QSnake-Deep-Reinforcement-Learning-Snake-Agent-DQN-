# 🐍 QSnake: Deep Reinforcement Learning Snake Agent (DQN)

An autonomous Snake game agent trained using **Deep Reinforcement Learning (DRL)** and **Deep Q-Network (DQN)**. The agent learns to play the game from scratch using trial-and-error interactions with the environment.

---

## 🚀 Overview

QSnake demonstrates how an AI agent can learn optimal gameplay strategies without any hard-coded rules. Using reinforcement learning, the agent improves over time by maximizing rewards (eating food) and minimizing penalties (collisions).

The project is implemented using:
- **Python**
- **PyTorch** (for neural networks)
- **Pygame** (for game environment)
- **Matplotlib** (for performance visualization)

Deep Q-Learning allows the agent to approximate action values using neural networks instead of traditional Q-tables, making it scalable for complex environments :contentReference[oaicite:0]{index=0}.

---

## 🧠 Key Features

- Deep Q-Network (DQN) based agent
- Compact **11-dimensional state representation**
- **Experience Replay** for stable training
- **Epsilon-Greedy Strategy** for exploration vs exploitation
- Lightweight model (CPU training supported)
- Real-time training visualization

---

## 🏗️ Project Structure
```bash
QSnake-DQN/
│── game.py # Snake game environment (Pygame)
│── agent.py # RL agent logic and training loop
│── model.py # Neural network (Linear Q-Net)
│── helper.py # Plotting and utilities
│── README.md

```

## ⚙️ Installation

### 1. Clone the repository
```bash
git clone https://github.com/hirakjyoti08/QSnake-Deep-Reinforcement-Learning-Snake-Agent-DQN-
cd QSnake-Deep-Reinforcement-Learning-Snake-Agent-DQN-
```
### 2. Run Agent file
```bash
python agent.py
```
## 🧩 How It Works

### 🔹 State Representation
The agent observes the environment using an **11-feature vector**, including:
- Danger (straight, left, right)
- Current movement direction
- Food location

### 🔹 Action Space
The agent chooses from:
- Move Straight
- Turn Right
- Turn Left

### 🔹 Learning Mechanism
The agent updates its knowledge using:
- **Bellman Equation**
- **Experience Replay Memory**
- **Neural Network approximation of Q-values**



