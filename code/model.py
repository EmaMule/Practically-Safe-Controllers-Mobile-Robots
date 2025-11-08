import numpy as np

# resistance force with components constant, linear and quadratic
# in the velocity
def resistance_force(x, params):
    f0, f1, f2 = params["f0"], params["f1"], params["f2"]
    x2 = x[1]
    return f0 + f1 * x2 + f2 * (x2**2)


def dynamics(x, u, params):
    m, v0 = params["m"], params["v0"]

    x2 = x[1]

    Fr = resistance_force(x, params)  # Resistance force

    dx1 = x2  # d(position)/dt = velocity
    dx2 = (-Fr / m) + (u / m)  # d(velocity)/dt
    dx3 = v0 - x2  # d(headway)/dt = lead_vel - host_vel

    return np.array([dx1, dx2, dx3])
