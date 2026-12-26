import random
from dataclasses import dataclass

from factories import ObserverFactory
from strategies import WeatherDataStrategy
from subject import WeatherStation

@dataclass(frozen=True, slots=True)
class SimulationConfig:
    weeks: int = 20
    add_probability: float = 0.25
    remove_probability: float = 0.2

class WeatherSimulation:
    def __init__(self,
                station: WeatherStation,
                strategy: WeatherDataStrategy,
                factory: ObserverFactory,
                config: SimulationConfig | None = None,
                random_generator: random.Random | None = None,):
        self._station = station
        self._strategy = strategy
        self._factory = factory
        self._config = config if config is not None else SimulationConfig()
        self._random_generator = random_generator if random_generator is not None else random.Random()

    def run(self) -> list[str]:
        logs: list[str] = []
        for week in range(1, self._config.weeks + 1):
            logs.extend(self._run_week(week))
        return logs

    def _run_week(self, week: int) -> list[str]:
        lines: list[str] = [f"\nWeek {week}:"]
        lines.extend(self._maybe_mutate_observers())
        data = self._strategy.next_weather()
        messages = self._station.update_weather(data)
        lines.extend(messages)
        return lines

    def _maybe_mutate_observers(self) -> list[str]:
        changes: list[str] = []
        if self._random_generator.random() < self._config.add_probability:
            new_observer = self._factory.create_random()
            self._station.attach(new_observer)
            changes.append(f"Adding: {new_observer.name}")
        if (
                self._station.observers
                and self._random_generator.random() < self._config.remove_probability
        ):
            target = self._random_generator.choice(self._station.observers)
            self._station.detach(target)
            changes.append(f"Removing: {target.name}")

        return changes
