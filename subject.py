from models import WeatherData
from observers import WeatherObserver


class WeatherStation:

    def __init__(self) -> None:
        self._observers: list[WeatherObserver] = []
        self._latest_data: WeatherData | None = None

    @property
    def observers(self) -> tuple[WeatherObserver, ...]:
        return tuple(self._observers)

    @property
    def latest_data(self) -> WeatherData | None:
        return self._latest_data

    def attach(self, observer: WeatherObserver) -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer: WeatherObserver) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def update_weather(self, data: WeatherData) -> list[str]:
        self._latest_data = data
        return self._notify_all(data)

    def _notify_all(self, data: WeatherData) -> list[str]:
        messages: list[str] = []
        for observer in tuple(self._observers):
            message = observer.update(data)
            if message is not None:
                messages.append(message)
        return messages