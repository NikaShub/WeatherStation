from abc import ABC, abstractmethod
from collections import deque

from models import WeatherData

class WeatherObserver(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        ...
    @abstractmethod
    def update(self, data: WeatherData) -> str | None:
        ...

class WeatherDisplay(WeatherObserver):
    @property
    def name(self) -> str:
        return "WeatherDisplay"

    def update(self, data: WeatherData) -> str:
        return (
            f"WeatherDisplay: Showing Temperature = {data.temperature}°C, "
            f"Humidity = {data.humidity}%, Wind Speed = {data.wind_speed} km/h"
        )

class TemperatureAlert(WeatherObserver):

    def __init__(self, threshold: int) -> None:
        self._threshold = threshold

    @property
    def threshold(self) -> int:
        return self._threshold

    @property
    def name(self) -> str:
        return f"TemperatureAlert (threshold={self._threshold}°C)"

    def update(self, data: WeatherData) -> str | None:
        if data.temperature > self._threshold:
            return (
                f"TemperatureAlert: **Alert! Temperature exceeded "
                f"{self._threshold}°C: {data.temperature}°C**"
            )
        return None

class HumidityAlert(WeatherObserver):
    def __init__(self, threshold: int) -> None:
        self._threshold = threshold

    @property
    def threshold(self) -> int:
        return self._threshold

    @property
    def name(self) -> str:
        return f"HumidityAlert (threshold={self._threshold}%)"

    def update(self, data: WeatherData) -> str | None:
        if data.humidity > self._threshold:
            return (
                f"HumidityAlert: **Alert! Humidity exceeded "
                f"{self._threshold}%: {data.humidity}%**"
            )
        return None


class WindSpeedAlert(WeatherObserver):
    def __init__(self) -> None:
        self._history: deque[int] = deque(maxlen=3)

    @property
    def name(self) -> str:
        return "WindSpeedAlert"

    def update(self, data: WeatherData) -> str:
        self._history.append(data.wind_speed)
        if len(self._history) == 3 and self._history[0] < self._history[1] < self._history[2]:
            return (
                f"WindSpeedAlert: **Alert! Wind speed is increasing: "
                f"{self._history[1]} km/h → {self._history[2]} km/h**"
            )
        return "WindSpeedAlert: No alert (No upward trend detected)"