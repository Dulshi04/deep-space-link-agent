"""Astronomy helpers: how far away is a body right now (or on a given date)?"""
from astropy.coordinates import get_body, solar_system_ephemeris
from astropy.time import Time

PLANETS = ["moon", "mercury", "venus", "mars", "jupiter", "saturn", "uranus", "neptune"]

# Spacecraft not in the planetary ephemeris: rough, clearly-labelled approximations.
APPROX_DISTANCES_KM = {
    "jwst": 1.5e6,          # orbits Sun-Earth L2, about 1.5 million km from Earth
}


def distance_from_earth_km(body: str, date: str | None = None) -> float:
    """Distance from Earth's centre to `body` in km. `date` is 'YYYY-MM-DD' (default: now)."""
    body = body.lower().strip()
    if body in APPROX_DISTANCES_KM:
        return APPROX_DISTANCES_KM[body]
    if body not in PLANETS:
        raise ValueError(f"Unknown body '{body}'. Try one of {PLANETS + list(APPROX_DISTANCES_KM)}")
    t = Time(date) if date else Time.now()
    with solar_system_ephemeris.set("builtin"):
        return float(get_body(body, t).distance.to("km").value)
