import numpy as np

# Makes 200 fake houses: price = 50 + 3*size - 2*age + noise
r = np.random.default_rng(0)
a = r.uniform(30, 200, 200)
b = r.uniform(0, 40, 200)
c = 50 + 3 * a - 2 * b + r.normal(0, 20, 200)
np.savetxt("data.csv", np.c_[a, b, c], delimiter=",", fmt="%.2f", header="size,age,price", comments="")
