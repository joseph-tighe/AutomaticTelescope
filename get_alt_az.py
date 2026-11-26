from astropy import units as u
from astropy.coordinates import SkyCoord, EarthLocation, AltAz
from astropy.time import Time
import matplotlib.pyplot as plt
from helpers import *
import numpy as np
class AltAzCalculator:
    def __init__(self, scope_lat, scope_lon, scope_height):
        self.location = EarthLocation(lat=scope_lat*u.deg, lon=scope_lon*u.deg, height=scope_height*u.m)
        self.frame = None
        self.coord = None
    def set_celestial_body(self, celestial_body : celestial_object):
        self.coord = SkyCoord(ra=celestial_body.ra*u.deg, dec=celestial_body.dec*u.deg, frame="icrs")
    def get_frame(self, start_time, end_time, interval_minutes, debug=False):
        duration_minutes = (end_time - start_time).to_value(u.min)
        count = int(np.floor(duration_minutes / interval_minutes)) + 1
        times = start_time + np.arange(count) * interval_minutes * u.min
        self.frame = AltAz(obstime=times, location=self.location)
        if debug:
            print(f"Generated AltAz frame with {count} time points from {start_time} to {end_time}.")
    def alt_az_curve(self, debug=False):
        altaz = self.coord.transform_to(self.frame)

        coordinates = list(zip(
            altaz.alt.deg,
            altaz.az.deg,
            altaz.obstime.datetime,
        ))
        if debug:
            print(f"Calculated {len(coordinates)} alt-az coordinates.")
        return coordinates
def plot_alt_az_curve(coordinates, celestial_body_name):
    co = np.zeros((len(coordinates), 3))
    co[:, 1] = np.linspace(0, 1, len(coordinates))
    #co[:, 0] = [c[0]<0 for c in coordinates]
    plt.scatter([c[1] for c in coordinates], [c[0] for c in coordinates], c=co)
    plt.xlabel("Azimuth (degrees)")
    plt.ylabel("Altitude (degrees)")
    plt.title(f"Altitude vs Azimuth for {celestial_body_name}")
    plt.xticks([0, 90, 180, 270, 360], ["North", "East", "South", "West", "North"])
    plt.grid()
    plt.show()
def mean_point_distance(coordinates):
    if len(coordinates) < 2:
        return 0.0

    alt = np.radians([point[0] for point in coordinates])
    az = np.radians([point[1] for point in coordinates])

    cos_sep = (
        np.sin(alt[:-1]) * np.sin(alt[1:])
        + np.cos(alt[:-1]) * np.cos(alt[1:]) * np.cos(az[1:] - az[:-1])
    )
    separations = np.degrees(np.arccos(np.clip(cos_sep, -1, 1)))
    return np.mean(separations)
def max_point_distance(coordinates):
    if len(coordinates) < 2:
        return 0.0

    alt = np.radians([point[0] for point in coordinates])
    az = np.radians([point[1] for point in coordinates])

    cos_sep = (
        np.sin(alt[:-1]) * np.sin(alt[1:])
        + np.cos(alt[:-1]) * np.cos(alt[1:]) * np.cos(az[1:] - az[:-1])
    )
    separations = np.degrees(np.arccos(np.clip(cos_sep, -1, 1)))
    return np.max(separations)
if __name__ == "__main__":
    calculator = AltAzCalculator(scope_lat=32, scope_lon=-110, scope_height=2000)
    celestial_body = celestial_object(name="M31", ra=10.625, dec=41.2)
    calculator.set_celestial_body(celestial_body)
    start_time = Time("2024-06-01 0:00:00")
    end_time = Time("2024-06-01 23:59:59")
    interval_minutes = .1
    calculator.get_frame(start_time, end_time, interval_minutes, True)
    cordinates = calculator.alt_az_curve(True)
    print(f"Mean point distance: {mean_point_distance(cordinates)} degrees")
    print(f"Max point distance: {max_point_distance(cordinates)} degrees")
    plot_alt_az_curve(cordinates, celestial_body.name)