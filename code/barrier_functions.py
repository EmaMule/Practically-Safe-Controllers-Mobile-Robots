from model import resistance_force
import numpy as np


def linear_alpha(x, params):
    gamma, h = params["gamma"], params["h"]
    """Alpha function"""
    return gamma * h(x, params)


def linear_alpha_prime(x, params):
    c, alpha = params["c"], params["alpha"]
    """Alpha function derivative"""
    return (1 + c) * alpha(x, params)


def h_quadratic(x, params):
    """Barrier function: h(x) = headway - time_headway * velocity"""
    x1, x2, x3 = x
    Th = 1.8 * x2
    return x3 - Th * x2


def h_quadratic_dot(x, u, params):
    x2 = x[1]
    m, v0 = params["m"], params["v0"]
    Fr = resistance_force(x, params)
    return (v0 - x2) + (3.6 * x2 * Fr) / m - (3.6 * x2 * u) / m


def h_linear(x, params):
    x1, x2, x3 = x
    Th = 1.8
    return x3 - Th * x2


def h_linear_dot(x, u, params):
    x2 = x[1]
    m, v0 = params["m"], params["v0"]
    Fr = resistance_force(x, params)
    return (v0 - x2) + (1.8 * Fr) / m - (1.8 * u) / m


def update_gamma(gamma_range, average, gamma):
    """Update gamma based on the number of events"""

    gamma_min, gamma_max = gamma_range

    log_gamma_min = np.log(gamma_min)
    log_gamma_max = np.log(gamma_max)

    log_gamma = log_gamma_max + average * (log_gamma_min - log_gamma_max)
    gamma = np.exp(log_gamma)

    return gamma
