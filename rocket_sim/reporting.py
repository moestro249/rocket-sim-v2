import csv
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter


def save_results(result, output_dir="results"):
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    csv_path = out / "flight_data.csv"
    with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(["time_s", "height_m", "velocity_m_s", "acceleration_m_s2",
                         "mass_kg", "thrust_N", "drag_N"])
        n = min(len(result.time), len(result.height), len(result.velocity),
                len(result.mass), len(result.thrust), len(result.drag))
        for i in range(n):
            a = result.acceleration[i] if i < len(result.acceleration) else 0.0
            writer.writerow([f"{result.time[i]:.4f}", f"{result.height[i]:.4f}",
                             f"{result.velocity[i]:.4f}", f"{a:.4f}",
                             f"{result.mass[i]:.4f}", f"{result.thrust[i]:.2f}",
                             f"{result.drag[i]:.2f}"])

    fig, axes = plt.subplots(2, 2, figsize=(13, 8))
    fig.suptitle("Rocket flight simulation", fontsize=16)
    axes[0, 0].plot(result.time, result.height, label="Height")
    axes[0, 0].axvline(result.burnout_time, linestyle="--", label="Burnout")
    axes[0, 0].set(xlabel="Time, s", ylabel="Height, m", title="Altitude vs time")
    axes[0, 0].legend(); axes[0, 0].grid(True)

    axes[0, 1].plot(result.time, result.velocity)
    axes[0, 1].axvline(result.burnout_time, linestyle="--")
    axes[0, 1].set(xlabel="Time, s", ylabel="Velocity, m/s", title="Velocity vs time")
    axes[0, 1].grid(True)

    axes[1, 0].plot(result.time[:-1], result.acceleration)
    axes[1, 0].axvline(result.burnout_time, linestyle="--")
    axes[1, 0].set(xlabel="Time, s", ylabel="Acceleration, m/s²", title="Acceleration vs time")
    axes[1, 0].grid(True)

    axes[1, 1].plot(result.time, result.mass)
    axes[1, 1].set(xlabel="Time, s", ylabel="Mass, kg", title="Mass vs time")
    axes[1, 1].grid(True)

    fig.tight_layout()
    fig.savefig(out / "flight_graphs.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    # Анимация положения ракеты на вертикальной траектории.
    fig, ax = plt.subplots(figsize=(6, 8))
    ax.set_xlim(-1, 1)
    ymax = max(result.apogee * 1.08, 1)
    ax.set_ylim(0, ymax)
    ax.set_xticks([])
    ax.set_ylabel("Altitude, m")
    ax.set_title("Vertical rocket flight")
    ax.grid(True, axis="y")
    (path_line,) = ax.plot([], [], linewidth=1.5)
    (rocket_dot,) = ax.plot([], [], marker="^", markersize=10)
    label = ax.text(0.04, 0.95, "", transform=ax.transAxes, va="top")

    stride = max(1, len(result.time) // 160)
    indices = list(range(0, len(result.time), stride))
    if indices[-1] != len(result.time) - 1:
        indices.append(len(result.time) - 1)

    def update(frame):
        idx = indices[frame]
        path_line.set_data([0] * (idx + 1), result.height[:idx + 1])
        rocket_dot.set_data([0], [result.height[idx]])
        label.set_text(f"t = {result.time[idx]:.1f} s\nh = {result.height[idx]:.0f} m")
        return path_line, rocket_dot, label

    animation = FuncAnimation(fig, update, frames=len(indices), interval=40, blit=True)
    animation.save(out / "flight_animation.gif", writer=PillowWriter(fps=20))
    plt.close(fig)

    summary = out / "summary.txt"
    summary.write_text(
        "ROCKET SIMULATION RESULTS\n"
        "=========================\n"
        f"Burnout time:       {result.burnout_time:.2f} s\n"
        f"Burnout height:     {result.burnout_height:.2f} m\n"
        f"Burnout velocity:   {result.burnout_velocity:.2f} m/s\n"
        f"Apogee:             {result.apogee:.2f} m\n"
        f"Time to apogee:     {result.time_to_apogee:.2f} s\n"
        f"Fuel consumed:      {result.fuel_used:.2f} kg\n"
        f"Maximum speed:      {result.max_speed:.2f} m/s\n"
        f"Maximum accel.:     {result.max_acceleration_g:.2f} g\n",
        encoding="utf-8"
    )
    return out


def save_parameter_table(rocket, engine, output_dir="results"):
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    rows = [
        ("Dry mass", rocket.dry_mass, "kg"),
        ("Fuel mass", rocket.fuel_mass, "kg"),
        ("Initial mass", rocket.initial_mass, "kg"),
        ("Diameter", rocket.diameter, "m"),
        ("Drag coefficient", rocket.drag_coefficient, "-"),
        ("Cross-sectional area", rocket.cross_section_area, "m²"),
        ("Engine thrust", engine.thrust, "N"),
        ("Specific impulse", engine.specific_impulse, "s"),
    ]
    with (out / "parameters.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(["Parameter", "Value", "Unit"])
        writer.writerows(rows)
