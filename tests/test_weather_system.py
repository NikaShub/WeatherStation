import random
from dataclasses import FrozenInstanceError

import pytest

from models import WeatherData
from observers import (
    HumidityAlert,
    TemperatureAlert,
    WeatherDisplay,
    WindSpeedAlert,
)
from strategies import (
    FixedWeatherStrategy,
    RandomWeatherStrategy,
)
from subject import WeatherStation


def test_weather_data_is_immutable() -> None:
    data = WeatherData(temperature=25, humidity=60, wind_speed=10)

    with pytest.raises(FrozenInstanceError):
        data.temperature = 30  # type: ignore[misc]


def test_weather_data_equality() -> None:
    a = WeatherData(temperature=25, humidity=60, wind_speed=10)
    b = WeatherData(temperature=25, humidity=60, wind_speed=10)
    c = WeatherData(temperature=26, humidity=60, wind_speed=10)

    assert a == b
    assert a != c


def test_weather_display_formats() -> None:
    display = WeatherDisplay()
    data = WeatherData(temperature=28, humidity=60, wind_speed=10)

    assert display.name == "WeatherDisplay"
    assert display.update(data) == (
        "WeatherDisplay: Showing Temperature = 28°C, Humidity = 60%, Wind Speed = 10 km/h"
    )


@pytest.mark.parametrize(
    ("threshold", "temp", "expects_alert"),
    [
        (30, 29, False),
        (30, 30, False),
        (30, 31, True),
        (0, 1, True),
        (40, 45, True),
    ],
)
def test_temperature_alert(threshold: int, temp: int, expects_alert: bool) -> None:
    alert = TemperatureAlert(threshold=threshold)
    data = WeatherData(temperature=temp, humidity=50, wind_speed=5)

    result = alert.update(data)

    assert alert.name == f"TemperatureAlert (threshold={threshold}°C)"
    if expects_alert:
        assert result == (
            f"TemperatureAlert: **Alert! Temperature exceeded {threshold}°C: {temp}°C**"
        )
    else:
        assert result is None


@pytest.mark.parametrize(
    ("threshold", "humidity", "expects_alert"),
    [
        (75, 70, False),
        (75, 75, False),
        (75, 76, True),
        (90, 90, False),
        (90, 95, True),
    ],
)
def test_humidity_alert(threshold: int, humidity: int, expects_alert: bool) -> None:
    alert = HumidityAlert(threshold=threshold)
    data = WeatherData(temperature=20, humidity=humidity, wind_speed=5)

    result = alert.update(data)

    assert alert.name == f"HumidityAlert (threshold={threshold}%)"
    if expects_alert:
        assert result == (f"HumidityAlert: **Alert! Humidity exceeded {threshold}%: {humidity}%**")
    else:
        assert result is None


def test_wind_speed_alert() -> None:
    alert = WindSpeedAlert()
    assert alert.name == "WindSpeedAlert"

    no_alert = "WindSpeedAlert: No alert (No upward trend detected)"
    sequence = [
        (10, no_alert),
        (12, no_alert),
        (15, "WindSpeedAlert: **Alert! Wind speed is increasing: 12 km/h → 15 km/h**"),
        (20, "WindSpeedAlert: **Alert! Wind speed is increasing: 15 km/h → 20 km/h**"),
        (20, no_alert),
        (25, no_alert),
        (30, "WindSpeedAlert: **Alert! Wind speed is increasing: 25 km/h → 30 km/h**"),
        (5, no_alert),
        (10, no_alert),
        (15, "WindSpeedAlert: **Alert! Wind speed is increasing: 10 km/h → 15 km/h**"),
    ]

    for wind, expected in sequence:
        data = WeatherData(temperature=20, humidity=50, wind_speed=wind)
        assert alert.update(data) == expected


def test_weather_station() -> None:
    station = WeatherStation()
    data = WeatherData(temperature=25, humidity=50, wind_speed=10)

    assert station.observers == ()
    assert station.latest_data is None
    assert station.update_weather(data) == []
    assert station.latest_data == data

    station.detach(WeatherDisplay())
    assert station.observers == ()


def test_weather_station_attach_and_detach() -> None:
    station = WeatherStation()
    display = WeatherDisplay()
    temp_alert = TemperatureAlert(threshold=30)

    station.attach(display)
    station.attach(temp_alert)
    station.attach(display)

    assert len(station.observers) == 2

    data = WeatherData(temperature=32, humidity=60, wind_speed=10)
    messages = station.update_weather(data)

    assert station.latest_data == data
    assert len(messages) == 2

    station.detach(temp_alert)
    assert len(station.observers) == 1
    assert len(station.update_weather(data)) == 1


def test_weather_station_none_messages() -> None:
    station = WeatherStation()
    station.attach(TemperatureAlert(threshold=30))
    station.attach(HumidityAlert(threshold=80))

    cool_dry = WeatherData(temperature=20, humidity=40, wind_speed=5)
    assert station.update_weather(cool_dry) == []


def test_fixed_weather_strategy_raises_on_empty() -> None:
    with pytest.raises(ValueError, match="at least one"):
        FixedWeatherStrategy([])

    snapshots = [
        WeatherData(temperature=25, humidity=50, wind_speed=5),
        WeatherData(temperature=26, humidity=55, wind_speed=6),
    ]
    strategy = FixedWeatherStrategy(snapshots)

    assert strategy.has_next is True
    assert strategy.next_weather() == snapshots[0]
    assert strategy.has_next is True
    assert strategy.next_weather() == snapshots[1]
    assert strategy.has_next is False

    with pytest.raises(StopIteration):
        strategy.next_weather()


def test_fixed_weather_strategy() -> None:
    source = [WeatherData(temperature=25, humidity=50, wind_speed=5)]
    strategy = FixedWeatherStrategy(source)
    source.clear()

    assert strategy.has_next is True
    assert strategy.next_weather() == WeatherData(temperature=25, humidity=50, wind_speed=5)


def test_random_weather_strategy() -> None:
    s1 = RandomWeatherStrategy(
        random_generator=random.Random(7),
        temp_range=(15, 20),
        humidity_range=(40, 50),
        wind_range=(5, 10),
    )
    s2 = RandomWeatherStrategy(
        random_generator=random.Random(7),
        temp_range=(15, 20),
        humidity_range=(40, 50),
        wind_range=(5, 10),
    )

    for _ in range(10):
        d1 = s1.next_weather()
        d2 = s2.next_weather()
        assert d1 == d2
        assert 15 <= d1.temperature <= 20
        assert 40 <= d1.humidity <= 50
        assert 5 <= d1.wind_speed <= 10
