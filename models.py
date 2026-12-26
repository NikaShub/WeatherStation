from dataclasses import dataclass


@dataclass(frozen=True)
class WeatherData:
    
    temperature: int
    humidity: int
    wind_speed: int