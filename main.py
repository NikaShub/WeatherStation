import random

from factories import ObserverFactory, ObserverType
from models import WeatherData
from simulation import SimulationConfig, WeatherSimulation
from strategies import (
    ChainedWeatherStrategy,
    FixedWeatherStrategy,
    RandomWeatherStrategy,
)
from subject import WeatherStation


def build_default_simulation(seed: int | None = None) -> WeatherSimulation:
    random_generator = random.Random(seed)
    station = WeatherStation()
    factory = ObserverFactory(random_generator=random_generator)

    station.attach(factory.create(ObserverType.DISPLAY))
    station.attach(factory.create(ObserverType.TEMPERATURE))
    station.attach(factory.create(ObserverType.HUMIDITY))
    station.attach(factory.create(ObserverType.WIND))

    initial_snapshots = [
        WeatherData(temperature=28, humidity=60, wind_speed=10),
        WeatherData(temperature=30, humidity=65, wind_speed=12),
        WeatherData(temperature=32, humidity=70, wind_speed=15),
    ]

    strategy = ChainedWeatherStrategy(
        initial=FixedWeatherStrategy(initial_snapshots),
        fallback=RandomWeatherStrategy(random_generator=random_generator),
    )

    config = SimulationConfig(
        weeks=20,
        add_probability=0.25,
        remove_probability=0.2,
    )

    return WeatherSimulation(
        station=station,
        strategy=strategy,
        factory=factory,
        config=config,
        random_generator=random_generator,
    )


def main() -> None:
    simulation = build_default_simulation()
    for line in simulation.run():
        print(line)


if __name__ == "__main__":
    main()
