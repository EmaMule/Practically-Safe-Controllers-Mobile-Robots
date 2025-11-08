import argparse
from simulation import simulation_loop
from barrier_functions import *
from plots import *

# Argument parser
parser = argparse.ArgumentParser()

parser.add_argument("--m", default=1650.0, type=float, help="Host vehicle mass")
parser.add_argument("--v0", default=13.89, type=float, help="Lead vehicle speed")
parser.add_argument(
    "--v_d", default=22.0, type=float, help="Desired host vehicle speed"
)
parser.add_argument(
    "--friction_terms",
    default=[0.1, 5.0, 0.25],
    type=float,
    nargs="+",
    help="friction terms",
)
parser.add_argument(
    "--epsilon",
    default=2.5,
    type=float,
    help="tuning parameter for regularization",
)
parser.add_argument(
    "--gamma",
    default=0.1,
    type=float,
    help="alpha-function parameter (performance vs safety)",
)
parser.add_argument(
    "--dynamic_gamma",
    default=False,
    type=bool,
    action=argparse.BooleanOptionalAction,
    help="dynamic gamma",
)
parser.add_argument("--h_min", default=0.0005, type=float, help="h_min")
parser.add_argument("--c", default=9.18, type=float, help="c")
parser.add_argument(
    "--Hz",
    default=[20.0],
    type=float,
    nargs="+",
    help="Controller sampling time, default 20Hz",
)
parser.add_argument("--dt", default=1e-3, type=float, help="Simulation time step")
parser.add_argument("--t_end", default=100.0, type=float, help="Simulation duration")
parser.add_argument("--controller_gain", default=10, type=float, help="Controller gain")
parser.add_argument(
    "--x0",
    default=[0.0, 13.88844356, 347.20000067],
    type=float,
    nargs="+",
    help="Initial state",
)
parser.add_argument("--h", default="h_quadratic", type=str, help="h function")
parser.add_argument(
    "--use_robustness",
    default=True,
    type=bool,
    action=argparse.BooleanOptionalAction,
    help="use robustness term",
)
parser.add_argument(
    "--controller_type", default="event_based", type=str, help="controller type"
)
parser.add_argument("--alpha", default="linear_alpha", type=str, help="alpha function")
parser.add_argument(
    "--interval_plots",
    default=[],
    type=float,
    nargs="+",
    help="time interval for plots (start)",
)  # must be specified, no default value
parser.add_argument(
    "--output_folder",
    default="./outputs",
    type=str,
    help="output folder for plots and animations",
)
parser.add_argument(
    "--animation",
    default=False,
    type=bool,
    action=argparse.BooleanOptionalAction,
    help="create a video for the simulation",
)
parser.add_argument(
    "--highlight_updates",
    default=False,
    type=bool,
    action=argparse.BooleanOptionalAction,
    help="highlight when the input is update on the plots",
)
parser.add_argument(
    "--gamma_range",
    default=[0.1, 10],
    type=float,
    nargs="+",
    help="range for choosing gamma when using dynamic gamma",
)
parser.add_argument(
    "--beta",
    default=0.998,
    type=float,
    help="Smoothing factor for dynamic gamma",
)
args = parser.parse_args()

args_dict = vars(args)

if args_dict["interval_plots"] == []:
    args_dict["interval_plots"] = [0, args_dict["t_end"]]

histories = {}

for hertz in args_dict[
    "Hz"
]:  # for comparing the performance of the controller at different sampling rates

    # Convert to dictionary
    params = {
        "m": args_dict["m"],
        "v0": args_dict["v0"],
        "v_d": args_dict["v_d"],
        "f0": args_dict["friction_terms"][0],
        "f1": args_dict["friction_terms"][1],
        "f2": args_dict["friction_terms"][2],
        "epsilon": args_dict["epsilon"],
        "gamma": args_dict["gamma"],
        "h_min": args_dict["h_min"],
        "c": args_dict["c"],
        "Hz": hertz,
        "dt": args_dict["dt"],
        "t_end": args_dict["t_end"],
        "controller_gain": args_dict["controller_gain"],
        "x0": args_dict["x0"],
        "use_robustness": args_dict["use_robustness"],
        "controller_type": args_dict["controller_type"],
        "alpha": args_dict["alpha"],
        "dynamic_gamma": args_dict["dynamic_gamma"],
        "gamma_range": args_dict["gamma_range"],
        "beta": args_dict["beta"],
    }
    output_folder = args_dict["output_folder"] + f"/outputs_{hertz}Hz"

    # change the hdot and alpha prime functions as well as h and alpha with the actual functions

    if args_dict["h"] == "h_quadratic":
        params["h"] = h_quadratic
        params["h_dot"] = h_quadratic_dot
    elif args_dict["h"] == "h_linear":
        params["h"] = h_linear
        params["h_dot"] = h_linear_dot
    else:
        raise ValueError("NOT IMPLEMENTED YET")

    if args_dict["alpha"] == "linear_alpha":
        params["alpha"] = linear_alpha
        params["alpha_prime"] = linear_alpha_prime
    else:
        raise ValueError("NOT IMPLEMENTED YET")

    # Create output folder
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    # Run simulation
    history_dict = simulation_loop(params)

    # Save history
    histories[f"{hertz}Hz"] = history_dict

    # Save Plots
    build_plots(
        time_interval=args_dict["interval_plots"],
        history_dict=history_dict,
        highlight_updates=args_dict["highlight_updates"],
        params=params,
        output_folder=output_folder,
    )

    if args_dict["animation"]:

        # Save Animation
        animate_car_following(
            state_history=history_dict["state"],
            time=history_dict["time"],
            params=params,
            output_folder=output_folder,
        )

output_folder = args_dict["output_folder"] + "/comparison"

# Create output folder
if not os.path.exists(output_folder):
    os.makedirs(output_folder)

build_comparison_plots(
    time_interval=args_dict["interval_plots"],
    history_dicts=histories,
    params=params,
    output_folder=output_folder,
)
