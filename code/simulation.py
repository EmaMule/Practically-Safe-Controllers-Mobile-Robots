from model import dynamics
from controllers import *
from barrier_functions import *
import numpy as np


# propagate dynamics (euler integration)
def simulation_step(x, t, u, params):
    dt = params["dt"]
    dx = dynamics(x, u, params)
    x += dx * dt
    t += dt
    return x, t


def simulation_loop(params):

    x0, controller_type = params["x0"], params["controller_type"]
    t_end = params["t_end"]
    Ts = 1 / params["Hz"]
    h = params["h"]
    h_dot = params["h_dot"]
    alpha_prime = params["alpha_prime"]
    alpha = params["alpha"]
    gamma_range = params["gamma_range"]

    # initialization
    t = 0.0
    u = 0.0
    x = np.array(x0)
    next_sample_time = 0.0

    if controller_type == "fixed_time":
        controller = fixed_time_controller
    elif controller_type == "event_based":
        controller = event_based_controller
    else:
        Exception("Controller not defined")

    # history logging
    history_dict = {
        "time": [],
        "state": [],
        "h": [],
        "u": [],
        "u_nom": [],
        "h_dot": [],
        "alpha_prime": [],
        "alpha": [],
        "updates": [],
        "gamma": [],
    }

    # initial control input
    u = fixed_time_controller(x, u, params)

    average_events = 0.5  # starting with safest value of gamma

    beta = params["beta"]

    while t <= t_end:

        prev_u = u

        # CONTROLLER
        if next_sample_time <= t:

            if params["dynamic_gamma"]:
                cond = barrier_condition_violated(x, u, params)
                average_events = average_events * beta + cond * (
                    1 - beta
                )  # moving average
                params["gamma"] = update_gamma(
                    gamma_range, average_events, params["gamma"]  # updating gamma
                )

            u = controller(x, u, params)

            next_sample_time += Ts

        # LOG
        history_dict["time"].append(t)
        history_dict["state"].append(x.copy())
        history_dict["h"].append(h(x, params))
        history_dict["h_dot"].append(h_dot(x, u, params))
        history_dict["alpha_prime"].append(alpha_prime(x, params))
        history_dict["alpha"].append(alpha(x, params))
        history_dict["u"].append(u)
        history_dict["u_nom"].append(nominal_control(x, params))  # for the plots
        if u != prev_u:
            history_dict["updates"].append(t)
        history_dict["gamma"].append(params["gamma"])

        # SIMULATION
        x, t = simulation_step(x, t, u, params)

    # Convert all lists in history_dict to NumPy arrays
    history_dict = {key: np.array(value) for key, value in history_dict.items()}

    return history_dict
