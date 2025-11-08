import os
import matplotlib.pyplot as plt
from matplotlib import animation
import matplotlib.ticker as ticker
import numpy as np

plt.rcParams.update(
    {
        "axes.titlesize": 27,
        "axes.labelsize": 27,
        "xtick.labelsize": 15,
        "ytick.labelsize": 15,
        "legend.fontsize": 18,
    }
)


def build_plots(
    time_interval, history_dict, highlight_updates, params, output_folder="./outputs"
):

    dt, v_d, v0, hertz, t_end = (
        params["dt"],
        params["v_d"],
        params["v0"],
        params["Hz"],
        params["t_end"],
    )

    time = history_dict["time"]
    state_history = history_dict["state"]
    h_history = history_dict["h"]
    u_history = history_dict["u"]
    # u_nom_history = history_dict['u_nom']
    h_dot_history = history_dict["h_dot"]
    alpha_prime_history = history_dict["alpha_prime"]
    alpha_history = history_dict["alpha"]
    updates_history = history_dict["updates"]
    gamma_history = history_dict["gamma"]

    samples_per_sec = int(1 / dt)
    time_interval[0] = max(0, time_interval[0])
    time_interval[1] = min(t_end, time_interval[1])
    interval_min = int(time_interval[0] * samples_per_sec)
    interval_max = int(time_interval[1] * samples_per_sec)

    ti_string = str(time_interval[0]) + "-" + str(time_interval[1])

    interval_time = time[interval_min:interval_max]
    updates_history = np.array(updates_history)[
        (np.array(updates_history) >= interval_time[0])
        & (np.array(updates_history) <= interval_time[-1])
    ]

    # define formatter
    formatter = ticker.ScalarFormatter(useMathText=True)
    formatter.set_scientific(True)  # Enable scientific notation
    formatter.set_powerlimits(
        (-2, 3)
    )  # Only use scientific notation for very large/small values
    formatter.set_useOffset(False)  # Avoid regrouping constant values

    # Plot barrier function h(x)
    plt.figure(figsize=(10, 6))
    plt.plot(
        interval_time,
        h_history[interval_min:interval_max],
        label="Barrier function $h(x)$",
    )
    plt.axhline(0, color="red", linestyle="--", label="Safety boundary ($h=0$)")
    if highlight_updates:
        highlight_y = h_history[np.isin(time, updates_history)]
        plt.scatter(
            updates_history, highlight_y, color="red", s=25, label="updates", zorder=3
        )
    plt.ylabel("$h(x)$")
    plt.xlabel("Time (s)")
    plt.title("Barrier Function h(x)")
    plt.gca().yaxis.set_major_formatter(formatter)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(f"{output_folder}/barrier_function_{hertz}Hz_{ti_string}.png")
    plt.close()

    # Plot velocity
    plt.figure(figsize=(10, 6))
    plt.plot(
        interval_time,
        state_history[interval_min:interval_max, 1],
        label="Host velocity",
    )
    # plt.axhline(v_d, color='orange', linestyle='--', label='Desired velocity')
    plt.axhline(v0, color="purple", linestyle="--", label="Lead velocity")
    if highlight_updates:
        highlight_y = state_history[:, 1][np.isin(time, updates_history)]
        plt.scatter(
            updates_history, highlight_y, color="red", s=25, label="updates", zorder=3
        )
    plt.ylabel("Velocity (m/s)")
    plt.xlabel("Time (s)")
    plt.title("Velocities")
    plt.gca().yaxis.set_major_formatter(formatter)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(f"{output_folder}/velocity_{hertz}Hz_{ti_string}.png")
    plt.close()

    # Plot positions
    plt.figure(figsize=(10, 6))
    plt.plot(
        interval_time,
        state_history[interval_min:interval_max, 0],
        label="Host position",
    )
    plt.plot(
        interval_time,
        state_history[interval_min:interval_max, 0]
        + state_history[interval_min:interval_max, 2],
        label="Lead position",
    )
    plt.ylabel("Position (m)")
    plt.xlabel("Time (s)")
    plt.title("Positions")
    plt.gca().yaxis.set_major_formatter(formatter)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(f"{output_folder}/positions_{hertz}Hz_{ti_string}.png")
    plt.close()

    # Plot headway
    plt.figure(figsize=(10, 6))
    plt.plot(
        interval_time,
        state_history[interval_min:interval_max, 2],
        label="Headway distance",
    )
    plt.ylabel("Headway (m)")
    plt.xlabel("Time (s)")
    plt.title("Headway")
    plt.gca().yaxis.set_major_formatter(formatter)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(f"{output_folder}/headway_{hertz}Hz_{ti_string}.png")
    plt.close()

    # Plot control inputs
    plt.figure(figsize=(10, 6))
    plt.plot(interval_time, u_history[interval_min:interval_max], label="Input $u(x)$")
    # plt.plot(interval_time, u_nom_history[interval_min:interval_max], linestyle='--', label='Desired Input $u_{nom}(x)$')
    plt.ylabel("$u(x) (N) $")
    plt.xlabel("Time (s)")
    plt.title("Input Forces")
    plt.gca().yaxis.set_major_formatter(formatter)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(f"{output_folder}/control_{hertz}Hz_{ti_string}.png")
    plt.close()

    # Plot h_dot and -alpha
    plt.figure(figsize=(10, 6))
    plt.plot(
        interval_time, h_dot_history[interval_min:interval_max], label=r"$\dot{h}(x)$"
    )
    plt.plot(
        interval_time, -alpha_history[interval_min:interval_max], label="$-alpha(h(x))$"
    )
    plt.xlabel("Time (s)")
    plt.title("Barrier Condition")
    plt.gca().yaxis.set_major_formatter(formatter)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(f"{output_folder}/barrier_condition_{hertz}Hz_{ti_string}.png")
    plt.close()

    # Plot h_dot and -alpha_prime
    plt.figure(figsize=(10, 6))
    plt.plot(
        interval_time, h_dot_history[interval_min:interval_max], label=r"$\dot{h}(x)$"
    )
    plt.plot(
        interval_time,
        -alpha_prime_history[interval_min:interval_max],
        label="$-alpha'(h(x))$",
    )
    plt.plot(
        interval_time, -alpha_history[interval_min:interval_max], label="$-alpha(h(x))$"
    )
    if highlight_updates:
        highlight_y = -alpha_prime_history[np.isin(time, updates_history)]
        plt.scatter(
            updates_history, highlight_y, color="red", s=25, label="updates", zorder=3
        )
    plt.xlabel("Time (s)")
    plt.title("Trigger Condition")
    plt.gca().yaxis.set_major_formatter(formatter)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(f"{output_folder}/trigger_condition_{hertz}Hz_{ti_string}.png")
    plt.close()

    # Gamma
    plt.figure(figsize=(10, 6))
    plt.plot(interval_time, gamma_history[interval_min:interval_max], label=r"$\gamma$")
    plt.xlabel("Time (s)")
    plt.title("Gamma")
    plt.gca().yaxis.set_major_formatter(formatter)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(f"{output_folder}/gamma_{hertz}Hz_{ti_string}.png")
    plt.close()


def build_comparison_plots(
    time_interval, history_dicts, params, output_folder="./outputs"
):

    dt, t_end = params["dt"], params["t_end"]

    samples_per_sec = int(1 / dt)
    time_interval[0] = max(0, time_interval[0])
    time_interval[1] = min(t_end, time_interval[1])
    interval_min = int(time_interval[0] * samples_per_sec)
    interval_max = int(time_interval[1] * samples_per_sec)

    ti_string = str(time_interval[0]) + "-" + str(time_interval[1])

    # define formatter
    formatter = ticker.ScalarFormatter(useMathText=True)
    formatter.set_scientific(True)  # Enable scientific notation
    formatter.set_powerlimits(
        (-2, 3)
    )  # Only use scientific notation for very large/small values
    formatter.set_useOffset(False)  # Avoid regrouping constant values

    # Plot barrier function h(x)
    plt.figure(figsize=(10, 6))
    plt.axhline(0, color="red", linestyle="--", label="Safety boundary ($h=0$)")

    for hertz in history_dicts:
        time = history_dicts[hertz]["time"]
        h_history = history_dicts[hertz]["h"]
        plt.plot(
            time[interval_min:interval_max],
            h_history[interval_min:interval_max],
            label=hertz,
        )

    plt.ylabel("$h(x)$")
    plt.xlabel("Time (s)")
    plt.title("Barrier Function h(x)")
    plt.gca().yaxis.set_major_formatter(formatter)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(f"{output_folder}/barrier_function_comparison_{ti_string}.png")
    plt.close()


def animate_car_following(
    state_history, time, params, output_folder="./output", fps=30, interval=50
):

    dt, hertz = params["dt"], params["Hz"]

    samples_per_sec = int(1 / dt)
    sample_step = int(samples_per_sec / 10)

    # Sample the data
    sampled_time = time[::sample_step]
    sampled_state_history = state_history[::sample_step]
    num_steps = len(sampled_time)

    # Extract positions from the sampled state history
    host_positions = sampled_state_history[:, 0]
    headways = sampled_state_history[:, 2]
    leader_positions = host_positions + headways  # Leader's position

    # --- Animation Setup ---
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.set_xlabel("Position (m)")
    ax.set_yticks([])  # Hide y-axis since we're only interested in horizontal positions

    # Set axis limits (adjust as needed)
    margin = 20
    bottom_limit = min(min(leader_positions), min(host_positions)) - margin
    top_limit = max(max(leader_positions), max(host_positions)) + margin
    ax.set_xlim(bottom_limit, top_limit)
    ax.set_ylim(-1, 1)

    # Plot initial positions of the cars
    (host_car,) = ax.plot([], [], "bo", markersize=10, label="Host")
    (leader_car,) = ax.plot([], [], "ro", markersize=10, label="Lead")
    (headway_line,) = ax.plot([], [], "k--", lw=2, label="Headway")
    ax.legend(loc="upper left")

    def init():
        """Initialize the background of the animation."""
        host_car.set_data([], [])
        leader_car.set_data([], [])
        headway_line.set_data([], [])
        return host_car, leader_car, headway_line

    def animate(i):
        """Perform animation step."""
        # The host car is at ([host_positions[i]], [0])
        host_car.set_data([host_positions[i]], [0])

        # The leader car is at ([leader_positions[i]], [0])
        leader_car.set_data([leader_positions[i]], [0])

        # Draw a dashed line between the two cars to represent headway.
        headway_line.set_data([host_positions[i], leader_positions[i]], [0, 0])

        return host_car, leader_car, headway_line

    # Create the animation using the sampled data
    ani = animation.FuncAnimation(
        fig, animate, frames=num_steps, init_func=init, interval=interval, blit=True
    )

    plt.tight_layout()

    # Save the animation to a file if a filename is provided.
    filename = output_folder + f"/animation_{hertz}Hz.mp4"
    ani.save(filename, writer="ffmpeg", fps=fps)

    plt.close()
