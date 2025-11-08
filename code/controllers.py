from model import resistance_force
from qpsolvers import solve_qp
import numpy as np

from barrier_functions import h_quadratic


def nominal_control(x, params):
    """Nominal controller for tracking desired speed v_d."""
    m, v_d, controller_gain = params["m"], params["v_d"], params["controller_gain"]
    x2 = x[1]
    Fr = resistance_force(x, params)
    return -controller_gain * (m / 2) * (x2 - v_d) + Fr


def safety_filter(u_nom, x_sampled, params):
    """Solves CBF-QP using qpsolvers."""

    v0, m = params["v0"], params["m"]
    alpha = params["alpha"]

    # Solve QP: minimize ||u - u_nom||^2
    #           s.t. Lf_h + Lg_h * u >= -alpha(h(x))
    x2 = x_sampled[1]
    Fr = resistance_force(x_sampled, params)

    # Compute Lf_h and Lg_h terms
    if params["h"] is h_quadratic: #ugly check
        Lf_h = (v0 - x2) + (3.6 * x2 * Fr) / m
        Lg_h = (-3.6 * x2) / m
    else:
        Lf_h = (v0 - x2) + (1.8 * Fr) / m
        Lg_h = (-1.8) / m

    # Write the problem in QP form (u^T * P * u + q^T * u)
    #                              (s.t. G*u <= h_constraint)
    P = np.array(
        [[2.0]]
    )  # P = 2 (since objective is (u - u_nom)^2 = u^2 - 2u_nom u + u_nom^2)
    q = np.array([-2 * u_nom])  # q = -2 * u_nom
    G = np.array([[-Lg_h]])  # G = -Lg_h (to encode Lg_h * u >= ...)
    h_constraint = np.array(
        [alpha(x_sampled, params) + Lf_h]
    )  # h_constraint = alpha(h(x)) + Lf_h # CRITICAL

    # Solve QP
    try:

        # u_closed_form = (Lf_h + alpha(x_sampled, params)) / (-Lg_h)
        # print(f"Closed form solution: {min(-q/P, u_closed_form)}")

        u_opt = solve_qp(
            P=P, q=q, G=G, h=h_constraint, solver="quadprog"
        )  # TRY ALSO HPIPM SOLVER
        # print(f"Solver: {u_opt}")

        return u_opt[0]

    except Exception as e:
        print("QP failed! Falling back")
        print(e)
        return u_nom  # Fallback if QP fails


def get_robustness_term(x_sampled, params):
    x2 = x_sampled[1]
    m, epsilon = params["m"], params["epsilon"]
    Lg_h = (-3.6 * x2) / m
    return (1 / epsilon) * Lg_h


def fixed_time_controller(x_sampled, prev_u, params):

    use_robustness = params["use_robustness"]

    # compute nominal control
    u_nom = nominal_control(x_sampled, params)

    # apply safety filter
    u = safety_filter(u_nom, x_sampled, params)

    # add robustness term
    if use_robustness:
        robustness_term = get_robustness_term(x_sampled, params)
        u += robustness_term

    return u


def event_based_controller(x_sampled, prev_u, params):

    use_robustness = params["use_robustness"]

    # if the invariance condition is violated update the control
    if trigger_violated(x_sampled, prev_u, params):

        # compute the nominal control
        u_nom = nominal_control(x_sampled, params)

        # apply safety filter
        u = safety_filter(u_nom, x_sampled, params)

        # add robustness term
        if use_robustness:
            robustness_term = get_robustness_term(x_sampled, params)
            u += robustness_term

        return u

    # otherwise keep the previous control
    else:
        return prev_u


def trigger_violated(
    x_sampled, prev_u, params
):  # for trigger based update stratgy of the controller
    h_dot, alpha_prime = params["h_dot"], params["alpha_prime"]
    return h_dot(x_sampled, prev_u, params) <= -alpha_prime(x_sampled, params)


def barrier_condition_violated(x_sampled, prev_u, params):  # for dynamic gamma
    h_dot, alpha = params["h_dot"], params["alpha"]
    return h_dot(x_sampled, prev_u, params) <= -alpha(x_sampled, params)
