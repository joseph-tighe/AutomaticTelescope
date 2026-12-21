from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from astropy.time import Time


@dataclass(frozen=True, init=False)
class Location:
    """One telescope pointing at a specific time."""

    alt: float
    az: float
    timestamp: datetime

    def __init__(
        self,
        alt: float | None = None,
        az: float | None = None,
        timestamp: datetime | None = None,
        *,
        Alt: float | None = None,
        Az: float | None = None,
    ) -> None:
        if alt is None:
            alt = Alt
        if az is None:
            az = Az
        if alt is None or az is None:
            raise TypeError("Location requires alt and az values")

        if timestamp is None:
            timestamp = datetime.now(timezone.utc)
        elif not isinstance(timestamp, datetime):
            timestamp = datetime.fromisoformat(str(timestamp))
        if timestamp.tzinfo is None:
            timestamp = timestamp.replace(tzinfo=timezone.utc)

        object.__setattr__(self, "alt", float(alt))
        object.__setattr__(self, "az", float(az))
        object.__setattr__(self, "timestamp", timestamp)

    @property
    def Alt(self) -> float:
        return self.alt

    @property
    def Az(self) -> float:
        return self.az

    @property
    def altitude(self) -> float:
        return self.alt

    @property
    def azimuth(self) -> float:
        return self.az

    def __iter__(self):
        yield self.alt
        yield self.az
        yield self.timestamp

    def as_tuple(self) -> tuple[float, float, datetime]:
        return self.alt, self.az, self.timestamp

    def to_dict(self) -> dict[str, Any]:
        return {
            "alt": self.alt,
            "az": self.az,
            "timestamp": self.timestamp.isoformat(),
        }


# Explicit descriptive name kept as an alias for readability.
AltAzLocation = Location


@dataclass(frozen=True)
class CelestialObject:
    name: str
    ra: float
    dec: float

    def __post_init__(self) -> None:
        if not -90.0 <= float(self.dec) <= 90.0:
            raise ValueError("declination must be between -90 and 90 degrees")


# Backwards-compatible spelling used by the original code.
celestial_object = CelestialObject


def normalize_time(value: Time | datetime | str | None = None) -> Time:
    if value is None:
        return Time.now()
    if isinstance(value, Time):
        return value
    if isinstance(value, datetime):
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return Time(value)
    return Time(str(value))