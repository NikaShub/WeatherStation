import random
from abc import ABC, abstractmethod
from collections.abc import Sequence

from models import WeatherData


class WeatherDataStrategy(ABC):
    @abstractmethod
    def next_weather(self) -> WeatherData: ...


class FixedWeatherStrategy(WeatherDataStrategy):
    def __init__(self, snapshots: Sequence[WeatherData]) -> None:
        if not snapshots:
            massage = "FixedWeatherStrategy requires at least one WeatherData snapshot."
            raise ValueError(massage)
        self._snapshots = list(snapshots)
        self._index = 0

    @property
    def has_next(self) -> bool:
        return self._index < len(self._snapshots)

    def next_weather(self) -> WeatherData:
        if not self.has_next:
            message = "No more fixed weather snapshots available"
            raise StopIteration(message)
        snapshot = self._snapshots[self._index]
        self._index += 1
        return snapshot


class RandomWeatherStrategy(WeatherDataStrategy):
    def __init__(
        self,
        random_generator: random.Random | None = None,
        temp_range: tuple[int, int] = (10, 45),
        humidity_range: tuple[int, int] = (30, 100),
        wind_range: tuple[int, int] = (0, 45),
    ) -> None:
        self._random_generator = (
            random_generator if random_generator is not None else random.Random()
        )
        self._temp_range = temp_range
        self._humidity_range = humidity_range
        self._wind_range = wind_range

    def next_weather(self) -> WeatherData:
        return WeatherData(
            temperature=self._random_generator.randint(*self._temp_range),
            humidity=self._random_generator.randint(*self._humidity_range),
            wind_speed=self._random_generator.randint(*self._wind_range),
        )


class ChainedWeatherStrategy(WeatherDataStrategy):
    def __init__(
        self,
        initial: FixedWeatherStrategy,
        fallback: WeatherDataStrategy,
    ):
        self._initial = initial
        self._fallback = fallback

    def next_weather(self) -> WeatherData:
        if self._initial.has_next:
            message = "No more fixed weather snapshots available"
            raise StopIteration(message)
        return self._fallback.next_weather()
