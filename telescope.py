
from helpers import celestial_object
from get_alt_az import *

class Telescope:
    def __init__(self, long, lat, height, orient):
        self.longitude = long
        self.latitude = lat
        self.height = height #above the WGS84 reference ellipsoid thats something for me to figure out later
        self.orientation = orient
        self.time = Time.now()
        self.calc = None
        self.tracked_element = None
    def init_tracking(self, celestial_body : celestial_object):
        self.tracked_element = celestial_body
        self.ra = celestial_body.ra
        self.dec = celestial_body.dec
        self.time = Time.now()
        self.calc = AltAzCalculator(scope_lat=self.ra, scope_lon=self.dec, scope_height=self.height)
    def can_see(self, time=Time.now(), end_time=Time.now()):
        self.calc.set_celestial_body(celestial_body)
        self.calc.get_frame(start_time=self.time, end_time=self.end_time, interval_minutes=1)
        return np.all(np.array(self.calc.alt_az_curve()[:,0]) >= 0)
if __name__ == "__main__":
    