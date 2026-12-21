from collections.abc import Sequence
from datetime import datetime, timezone

import matplotlib.pyplot as plt
import numpy as np
from astropy import units as u
from astropy.coordinates import AltAz, EarthLocation, SkyCoord
from astropy.time import Time

from helpers import AltAzLocation, CelestialObject, normalize_time


class AltAzCalculator:
    def __init__(
        self,
        scope_lat: float,
        scope_lon: float,
        scope_height: float,
    ) -> None:
        self.location = EarthLocation(
            lat=scope_lat * u.deg,
            lon=scope_lon * u.deg,
            height=scope_height * u.m,
        )
        self.frame: AltAz | None = None
        self.coord: SkyCoord | None = None

    def set_celestial_body(self, celestial_body: CelestialObject) -> None:
        if not isinstance(celestial_body, CelestialObject):
            celestial_body = CelestialObject(
                name=getattr(celestial_body, "name", "Unknown"),
                ra=float(celestial_body.ra),
                dec=float(celestial_body.dec),
            )
        self.coord = SkyCoord(
            ra=celestial_body.ra * u.deg,
            dec=celestial_body.dec * u.deg,
            frame="icrs",
        )

    def get_frame(
        self,
        start_time: Time | datetime | str,
        end_time: Time | datetime | str,
        interval_minutes: float,
        debug: bool = False,
    ) -> None:
        interval_minutes = float(interval_minutes)
        if interval_minutes <= 0:
            raise ValueError("interval_minutes must be greater than zero")

        start = normalize_time(start_time)
        end = normalize_time(end_time)
        if end < start:
            raise ValueError("end_time must be at or after start_time")

        duration_minutes = np.asarray(
            (end - start).to_value(u.min),
            dtype=np.float64,
        ).item()
        count = int(np.floor(duration_minutes / interval_minutes)) + 1
        times = start + np.arange(count) * interval_minutes * u.min
        self.frame = AltAz(obstime=times, location=self.location)
        if debug:
            print(
                f"Generated AltAz frame with {count} time points "
                f"from {start} to {end}."
            )

    def alt_az_curve(self, debug: bool = False) -> list[AltAzLocation]:
        if self.coord is None:
            raise RuntimeError("A celestial body must be set before calculating a curve")
        if self.frame is None:
            raise RuntimeError("A time frame must be generated before calculating a curve")

        altaz = self.coord.transform_to(self.frame)
        altitude = altaz.alt
        azimuth = altaz.az
        if altitude is None or azimuth is None:
            raise RuntimeError("AltAz transformation did not produce altitude and azimuth")

        locations = [
            AltAzLocation(
                alt=float(alt),
                az=float(az),
                timestamp=timestamp.to_datetime(timezone=timezone.utc),
            )
            for alt, az, timestamp in zip(
                np.asarray(altitude.to_value(u.deg), dtype=np.float64),
                np.asarray(azimuth.to_value(u.deg), dtype=np.float64),
                altaz.obstime,
            )
        ]
        if debug:
            print(f"Calculated {len(locations)} alt-az locations.")
        return locations

    def plot_alt_az_curve(
        self,
        coordinates: Sequence[AltAzLocation | tuple[float, float, datetime]],
        celestial_body_name: str,
    ) -> None:
        points = [
            point.as_tuple() if isinstance(point, AltAzLocation) else point
            for point in coordinates
        ]
        plt.scatter([point[1] for point in points], [point[0] for point in points])
        plt.xlabel("Azimuth (degrees)")
        plt.ylabel("Altitude (degrees)")
        plt.title(f"Altitude vs Azimuth for {celestial_body_name}")
        plt.xticks([0, 90, 180, 270, 360], ["North", "East", "South", "West", "North"])
        plt.grid()
        plt.show()

    def mean_point_distance(
        self,
        coordinates: Sequence[AltAzLocation | tuple[float, float, datetime]],
    ) -> float:
        if len(coordinates) < 2:
            return 0.0
        points = [
            point.as_tuple() if isinstance(point, AltAzLocation) else point
            for point in coordinates
        ]
        return float(self._mean_or_max(points, maximum=False))

    def max_point_distance(
        self,
        coordinates: Sequence[AltAzLocation | tuple[float, float, datetime]],
    ) -> float:
        if len(coordinates) < 2:
            return 0.0
        points = [
            point.as_tuple() if isinstance(point, AltAzLocation) else point
            for point in coordinates
        ]
        return float(self._mean_or_max(points, maximum=True))

    @staticmethod
    def _mean_or_max(
        points: Sequence[tuple[float, float, datetime]],
        maximum: bool,
    ) -> float:
        alt = np.radians([point[0] for point in points])
        az = np.radians([point[1] for point in points])
        cos_sep = (
            np.sin(alt[:-1]) * np.sin(alt[1:])
            + np.cos(alt[:-1]) * np.cos(alt[1:]) * np.cos(az[1:] - az[:-1])
        )
        separations = np.degrees(np.arccos(np.clip(cos_sep, -1, 1)))
        return float(np.max(separations) if maximum else np.mean(separations))
