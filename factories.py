import random
from enum import StrEnum

from observers import (
    HumidityAlert,
    TemperatureAlert,
    WeatherDisplay,
    WeatherObserver,
    WindSpeedAlert,
)


class ObserverType(StrEnum):
    DISPLAY = "display"
    TEMPERATURE = "temperature"
    HUMIDITY = "humidity"
    WIND = "wind"


class ObserverFactory:
    def __init__(
        self,
        random_generator: random.Random | None = None,
        temp_threshold_range: tuple[int, int] = (25, 40),
        humidity_threshold_range: tuple[int, int] = (60, 90),
    ) -> None:
        self._random_generator = (
            random_generator if random_generator is not None else random.Random()
        )
        self._temp_threshold_range = temp_threshold_range
        self._humidity_threshold_range = humidity_threshold_range

    def create(
        self,
        observer_type: ObserverType,
        threshold: int | None = None,
    ) -> WeatherObserver:
        match observer_type:
            case ObserverType.DISPLAY:
                return WeatherDisplay()
            case ObserverType.TEMPERATURE:
                value = (
                    threshold
                    if threshold is not None
                    else self._random_generator.randint(*self._temp_threshold_range)
                )
                return TemperatureAlert(value)
            case ObserverType.HUMIDITY:
                value = (
                    threshold
                    if threshold is not None
                    else self._random_generator.randint(*self._humidity_threshold_range)
                )
                return HumidityAlert(value)
            case ObserverType.WIND:
                return WindSpeedAlert()

    def create_random(self) -> WeatherObserver:
        chosen_type = self._random_generator.choice(list(ObserverType))
        return self.create(chosen_type)
