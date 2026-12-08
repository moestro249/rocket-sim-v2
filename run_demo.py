from rocket_sim import Rocket, Engine, simulate_flight
from rocket_sim.reporting import save_results, save_parameter_table


def main():
    # Демонстрационный набор параметров. Это учебная модель, не проект реальной ракеты.
    rocket = Rocket(
        dry_mass=500.0,
        fuel_mass=1500.0,
        diameter=1.2,
        drag_coefficient=0.4,
    )
    engine = Engine(
        thrust=60000.0,
        specific_impulse=300.0,
    )
    result = simulate_flight(rocket, engine, dt=0.02)

    save_parameter_table(rocket, engine)
    save_results(result)

    print("\n=== ROCKET FLIGHT RESULTS ===")
    print(f"Burnout time:       {result.burnout_time:.2f} s")
    print(f"Burnout height:     {result.burnout_height:.2f} m")
    print(f"Burnout velocity:   {result.burnout_velocity:.2f} m/s")
    print(f"Apogee:             {result.apogee:.2f} m")
    print(f"Time to apogee:     {result.time_to_apogee:.2f} s")
    print(f"Maximum speed:      {result.max_speed:.2f} m/s")
    print(f"Maximum accel.:     {result.max_acceleration_g:.2f} g")
    print("\nFiles saved to the results/ folder:")
    print("- flight_graphs.png")
    print("- flight_animation.gif")
    print("- flight_data.csv")
    print("- parameters.csv")
    print("- summary.txt")


if __name__ == "__main__":
    main()
