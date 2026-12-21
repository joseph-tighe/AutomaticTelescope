from datetime import datetime

from astropy.time import Time, TimeDelta

from get_alt_az import AltAzCalculator
from helpers import AltAzLocation, CelestialObject, normalize_time


class Telescope:
    def __init__(self, long: float, lat: float, height: float, orient: float = 0.0) -> None:
        self.longitude = float(long)
        self.latitude = float(lat)
        self.height = float(height)
        self.orientation = float(orient)
        self.tracked_element: CelestialObject | None = None
        self.calc = AltAzCalculator(
            scope_lat=self.latitude,
            scope_lon=self.longitude,
            scope_height=self.height,
        )

    def init_tracking(self, celestial_body: CelestialObject) -> None:
        if not isinstance(celestial_body, CelestialObject):
            celestial_body = CelestialObject(
                name=getattr(celestial_body, "name", "Unknown"),
                ra=float(celestial_body.ra),
                dec=float(celestial_body.dec),
            )
        self.tracked_element = celestial_body
        self.ra = celestial_body.ra
        self.dec = celestial_body.dec
        self.calc.set_celestial_body(celestial_body)

    def _ensure_tracking(self) -> CelestialObject:
        if self.tracked_element is None:
            raise RuntimeError("Initialize tracking with init_tracking() first")
        return self.tracked_element

    def _get_course(
        self,
        start_time: Time | datetime | str,
        end_time: Time | datetime | str,
        interval_minutes: float = 1,
    ) -> list[AltAzLocation]:
        self._ensure_tracking()
        start = normalize_time(start_time)
        end = normalize_time(end_time)
        self.calc.get_frame(start, end, interval_minutes)
        return self.calc.alt_az_curve()

    @staticmethod
    def _visible_locations(
        locations: list[AltAzLocation],
    ) -> list[AltAzLocation]:
        return [location for location in locations if location.alt >= 0.0]

    def can_see(
        self,
        time: Time | datetime | str | None = None,
        end_time: Time | datetime | str | None = None,
    ) -> bool:
        start = normalize_time(time)
        end = start if end_time is None else normalize_time(end_time)
        if end_time is None:
            end = start + TimeDelta(60, format="sec")
        locations = self._get_course(start, end, 1)
        return bool(locations) and all(location.alt >= 0.0 for location in locations)

    def get_corse(
        self,
        start_time: Time | datetime | str | None = None,
        end_time: Time | datetime | str | None = None,
        interval_minutes: float = 1,
    ) -> list[AltAzLocation]:
        start = normalize_time(start_time)
        end = start if end_time is None else normalize_time(end_time)
        if end_time is None:
            end = start + TimeDelta(12 * 60 * 60, format="sec")
        locations = self._get_course(start, end, interval_minutes)
        return self._visible_locations(locations)

    # Preserve the public API spelling from the original project.
    get_course = get_corse


if __name__ == "__main__":
    m31 = CelestialObject(name="M31", ra=10.625, dec=41.2)
    telescope = Telescope(long=-110, lat=32, height=2000)
    telescope.init_tracking(m31)
    locations = telescope.get_corse()
    print(f"Telescope initialized for {telescope._ensure_tracking().name}")
    print(f"Visible locations: {len(locations)}")
