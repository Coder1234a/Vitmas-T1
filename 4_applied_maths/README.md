# Predator-Prey Model (Lotka-Volterra)

```
python main.py         # dt = 0.01
python main.py 0.001   # another time step
```

Equations: `dx/dt = 0.5x - 0.02xy` for prey and `dy/dt = 0.01xy - 0.3y` for predators. Start: 40 prey and 9 predators, from t = 0 to 100.

## Method

RK4 takes four slopes per step (start, middle twice, end) and uses their weighted average.

**Is it accurate?** The quantity `V = 0.01x - 0.3 ln(x) + 0.02y - 0.5 ln(y)` stays constant in the exact solution, so any change in it is error. With dt = 0.01, the largest change is 8.4e-12 for RK4 and 3.3e-2 for Euler. RK4 is therefore the right choice, and dt = 0.01 is small enough.

## Results

![time](time.png)

Prey swing between 7.06 and 79.80, predators between 8.63 and 54.89, and the cycle repeats about every 17.7 time units. Predators peak after prey: more food means more predators, they eat the prey down, then they starve and the prey recover.

![phase](phase.png)

The closed loop shows the cycle repeats exactly. The star at (30, 25) is the equilibrium, where both populations would stay constant.

**Limit:** the model assumes unlimited food for prey and nothing else affecting either animal.
