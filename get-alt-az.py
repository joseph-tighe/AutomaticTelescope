from astropy import units as u
from astropy.coordinates import SkyCoord, EarthLocation, AltAz
from astropy.time import Time

coord = SkyCoord(ra=10.625*u.deg, dec=41.2*u.deg, frame="icrs")
location = EarthLocation(lat=32*u.deg, lon=-110*u.deg, height=2000*u.m)
frame = AltAz(obstime=Time("2026-11-25 04:00"), location=location)

altaz = coord.transform_to(frame)
print(altaz.alt, altaz.az) #az: 0 = North az: 90 = East
