from astropy import units as u
from astropy.coordinates import SkyCoord, EarthLocation, AltAz
from astropy.time import Time
import matplotlib.pyplot as plt

#coord = SkyCoord(ra=10.625*u.deg, dec=41.2*u.deg, frame="icrs")
#coord = SkyCoord(ra=279.23*u.deg, dec=38.78*u.deg, frame="icrs")
#coord = SkyCoord(ra=90*u.deg, dec=0*u.deg, frame="icrs")
#coord = SkyCoord(ra=0*u.deg, dec=90*u.deg, frame="icrs")
#coord = SkyCoord(ra=45*u.deg, dec=45*u.deg, frame="icrs")
location = EarthLocation(lat=32*u.deg, lon=-110*u.deg, height=2000*u.m)
frames = []
for i in range(0, 24*60):
    #every half hour for the night
    time = Time("2026-06-01 18:00:00") + i*u.h/60
    frames.append(AltAz(obstime=time, location=location))

cordinates = []
for i, frame in enumerate(frames):
    altaz = coord.transform_to(frame)
    print(altaz.alt.deg, altaz.az.deg) #az: 0 = North az: 90 = East
    cordinates.append((altaz.alt.deg, altaz.az.deg))

    fraction = i / (len(frames) - 1)
    plt.scatter(
        altaz.az.deg,
        altaz.alt.deg,
        color=plt.cm.viridis(fraction),
        s=10
    )
plt.xlabel("Azimuth (deg)")
plt.ylabel("Altitude (deg)")
plt.show()