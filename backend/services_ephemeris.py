"""Swiss Ephemeris service for astronomical calculations."""
import os
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import logging

import pytz
from datetime import datetime as dt

try:
    import swisseph as swe
    SWE_AVAILABLE = True
except ImportError:
    swe = None  # type: ignore[assignment]
    SWE_AVAILABLE = False
    logging.getLogger(__name__).warning(
        "pyswisseph not installed. Ephemeris calculations unavailable. "
        "Install with: pip install pyswisseph==2.10.3.2 "
        "(requires C build tools on Windows — see docs/EPHEMERIS_INTEGRATION.md)"
    )

logger = logging.getLogger(__name__)


# =============================================================================
# INITIALIZATION
# =============================================================================

def initialize_ephemeris() -> None:
    """Initialize Swiss Ephemeris library. No-op when pyswisseph is unavailable."""
    if not SWE_AVAILABLE:
        return

    home = os.path.expanduser("~")
    ephe_path = os.path.join(home, ".swisseph")
    os.makedirs(ephe_path, exist_ok=True)

    try:
        swe.set_ephe_path(ephe_path)
        logger.info(f"Ephemeris initialized at {ephe_path}")
    except Exception as e:
        logger.error(f"Failed to initialize ephemeris: {e}")
        raise


# Initialize on module load
initialize_ephemeris()


# =============================================================================
# PLANET DEFINITIONS
# =============================================================================

PLANETS: Dict[int, str] = {}
ASTEROIDS: Dict[int, str] = {}

if SWE_AVAILABLE:
    PLANETS = {
        swe.SUN: "Sun",
        swe.MOON: "Moon",
        swe.MERCURY: "Mercury",
        swe.VENUS: "Venus",
        swe.MARS: "Mars",
        swe.JUPITER: "Jupiter",
        swe.SATURN: "Saturn",
        swe.URANUS: "Uranus",
        swe.NEPTUNE: "Neptune",
        swe.PLUTO: "Pluto",
    }
    ASTEROIDS = {
        swe.CHIRON: "Chiron",
        swe.CERES: "Ceres",
    }

# House systems: Placidus, Koch, Whole Sign, Equal, Porphyry
HOUSE_SYSTEMS = {
    'P': 'Placidus',
    'K': 'Koch',
    'W': 'Whole Sign',
    'E': 'Equal',
    'O': 'Porphyry',
}


# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================

def validate_birth_data(
    year: int,
    month: int,
    day: int,
    hour: int,
    minute: int,
    second: int = 0,
    latitude: float = None,
    longitude: float = None,
    timezone_offset: float = 0,
) -> List[str]:
    """
    Validate birth data.

    Returns list of validation errors (empty if valid).
    """
    errors = []

    # Date/time validation
    try:
        dt(year, month, day, hour, minute, second)
    except ValueError as e:
        errors.append(f"Invalid date/time: {e}")

    # Year range validation (Swiss Ephemeris covers 4000 BCE to 5400 CE)
    if year < -4000 or year > 5400:
        errors.append("Birth year must be between 4000 BCE and 5400 CE")

    # Coordinate validation
    if latitude is not None:
        if not (-90 <= latitude <= 90):
            errors.append("Latitude must be between -90 and 90 degrees")

    if longitude is not None:
        if not (-180 <= longitude <= 180):
            errors.append("Longitude must be between -180 and 180 degrees")

    # Timezone validation
    if not (-12 <= timezone_offset <= 14):
        errors.append("Timezone offset must be between -12 and +14 hours")

    return errors


def decimal_to_dms(decimal_degrees: float) -> Tuple[int, int, float]:
    """Convert decimal degrees to Degrees/Minutes/Seconds."""
    degrees = int(decimal_degrees)
    minutes_decimal = (decimal_degrees - degrees) * 60
    minutes = int(minutes_decimal)
    seconds = (minutes_decimal - minutes) * 60

    return degrees, minutes, seconds


def format_coordinate(longitude: float, latitude: float) -> str:
    """Format coordinates as readable string (e.g., '23°27'15\"E 0°0'0\"N')."""
    lon_d, lon_m, lon_s = decimal_to_dms(abs(longitude))
    lon_dir = 'E' if longitude > 0 else 'W'

    lat_d, lat_m, lat_s = decimal_to_dms(abs(latitude))
    lat_dir = 'N' if latitude > 0 else 'S'

    return f"{lon_d}°{lon_m}'{lon_s:.0f}\"{lon_dir} {lat_d}°{lat_m}'{lat_s:.0f}\"{lat_dir}"


def get_julian_day(
    year: int,
    month: int,
    day: int,
    hour: int,
    minute: int,
    second: int = 0,
    timezone_offset: float = 0,
) -> float:
    """
    Calculate Julian Day Number.

    Args:
        year: Birth year
        month: Birth month (1-12)
        day: Birth day (1-31)
        hour: Birth hour (0-23)
        minute: Birth minute (0-59)
        second: Birth second (0-59)
        timezone_offset: UTC offset (e.g., -5 for EST)

    Returns:
        Julian Day Number as float
    """
    # Convert to decimal hour in UTC
    time_decimal = hour + minute / 60 + second / 3600 - timezone_offset

    # Calculate Julian Day (swe.julday expects UTC time)
    jd = swe.julday(year, month, day, time_decimal)

    return jd


# =============================================================================
# PLANET CALCULATIONS
# =============================================================================

def calculate_planet_position(
    jd: float,
    planet_id: int,
    planet_name: str = None,
) -> Optional[Dict]:
    """
    Calculate single planet position.

    Returns dict with longitude, latitude, distance, speed.
    """
    try:
        result = swe.calc(jd, planet_id)

        # Check for calculation errors
        if result[5] < 0:
            logger.warning(f"Ephemeris error for {planet_name or planet_id}")
            return None

        longitude = result[0][0]
        latitude = result[0][1]
        distance = result[0][2]
        speed = result[3][0]

        return {
            "lon": round(longitude, 2),
            "lat": round(latitude, 2),
            "distance": round(distance, 6),
            "speed": round(speed, 5),
            "retrograde": speed < 0,
        }
    except Exception as e:
        logger.error(f"Error calculating planet {planet_name or planet_id}: {e}")
        return None


def calculate_all_planets(jd: float) -> Dict[str, Dict]:
    """
    Calculate positions of all planets.

    Returns dict: {planet_name: {lon, lat, distance, speed, retrograde}}
    """
    planet_data = {}

    for planet_id, planet_name in PLANETS.items():
        position = calculate_planet_position(jd, planet_id, planet_name)
        if position:
            planet_data[planet_name] = position

    return planet_data


def calculate_asteroids(jd: float, include_chiron: bool = True) -> Dict[str, Dict]:
    """
    Calculate positions of asteroids (optional).

    Args:
        jd: Julian Day Number
        include_chiron: Include Chiron in calculation

    Returns dict of asteroid positions
    """
    asteroid_data = {}

    asteroids = {swe.CHIRON: "Chiron"} if include_chiron else {}
    asteroids.update({
        swe.CERES: "Ceres",
        swe.PALLAS: "Pallas",
        swe.JUNO: "Juno",
        swe.VESTA: "Vesta",
    })

    for asteroid_id, asteroid_name in asteroids.items():
        try:
            position = calculate_planet_position(jd, asteroid_id, asteroid_name)
            if position:
                asteroid_data[asteroid_name] = position
        except Exception as e:
            logger.debug(f"Skipped asteroid {asteroid_name}: {e}")

    return asteroid_data


# =============================================================================
# HOUSES & ANGLES
# =============================================================================

def calculate_houses(
    jd: float,
    latitude: float,
    longitude: float,
    system: str = 'P',
) -> Dict:
    """
    Calculate house cusps and angles.

    Args:
        jd: Julian Day Number
        latitude: Birth latitude
        longitude: Birth longitude
        system: House system ('P'=Placidus, 'K'=Koch, etc.)

    Returns dict with house cusps and angles
    """
    try:
        cusps, ascmc = swe.houses(jd, latitude, longitude, system.encode())

        # Convert to dict
        houses = {}
        for i in range(12):
            houses[f"house_{i+1}"] = {
                "lon": round(cusps[i], 2),
                "cusp": i + 1,
            }

        angles = {
            "ascendant": round(ascmc[0], 2),  # Asc (House 1)
            "midheaven": round(ascmc[1], 2),  # MC (House 10)
            "descendant": round((ascmc[0] + 180) % 360, 2),  # Dsc
            "imum_coeli": round((ascmc[1] + 180) % 360, 2),  # IC
        }

        return {
            "houses": houses,
            "angles": angles,
            "house_system": HOUSE_SYSTEMS.get(system, system),
        }
    except Exception as e:
        logger.error(f"Error calculating houses: {e}")
        return None


# =============================================================================
# ASPECTS
# =============================================================================

def get_aspect(
    lon1: float,
    lon2: float,
    planet1: str = None,
    planet2: str = None,
) -> Optional[Dict]:
    """
    Calculate aspect between two planets.

    Major aspects (with orb):
    - Conjunction (0°) ±8°
    - Sextile (60°) ±6°
    - Square (90°) ±8°
    - Trine (120°) ±8°
    - Opposition (180°) ±8°
    """
    diff = abs(lon1 - lon2)

    # Normalize to 0-180°
    if diff > 180:
        diff = 360 - diff

    # Aspect definitions (angle, orb)
    aspects_config = {
        0: ("Conjunction", 8),
        60: ("Sextile", 6),
        90: ("Square", 8),
        120: ("Trine", 8),
        180: ("Opposition", 8),
    }

    for angle, (name, orb) in aspects_config.items():
        if abs(diff - angle) <= orb:
            actual_diff = diff - angle

            return {
                "angle": angle,
                "name": name,
                "orb": round(actual_diff, 2),
                "is_applying": actual_diff < 0,  # Applying if orb negative
                "planets": [planet1, planet2] if planet1 and planet2 else None,
            }

    return None


def calculate_aspects(planet_data: Dict[str, Dict]) -> List[Dict]:
    """
    Calculate all major aspects between planets.

    Returns list of aspects found
    """
    planets = list(planet_data.items())
    aspects = []

    # Check all planet pairs
    for i in range(len(planets)):
        for j in range(i + 1, len(planets)):
            planet1_name, planet1_data = planets[i]
            planet2_name, planet2_data = planets[j]

            aspect = get_aspect(
                planet1_data["lon"],
                planet2_data["lon"],
                planet1_name,
                planet2_name,
            )

            if aspect:
                aspects.append(aspect)

    return aspects


# =============================================================================
# COMPLETE CHART CALCULATION
# =============================================================================

def calculate_natal_chart(
    birth_date: str,  # "YYYY-MM-DD"
    birth_time: str,  # "HH:MM:SS"
    birth_city: str,
    latitude: float,
    longitude: float,
    timezone_str: str = "UTC",
    include_asteroids: bool = False,
    house_system: str = "P",
) -> Dict:
    """
    Calculate complete natal chart.

    Args:
        birth_date: Birth date as "YYYY-MM-DD"
        birth_time: Birth time as "HH:MM:SS"
        birth_city: City name (for reference)
        latitude: Birth latitude
        longitude: Birth longitude
        timezone_str: Timezone string (e.g., "America/New_York")
        include_asteroids: Include asteroids in calculation
        house_system: House system code ('P', 'K', 'W', 'E', 'O')

    Returns complete chart dict with planets, houses, aspects
    """
    if not SWE_AVAILABLE:
        raise RuntimeError(
            "pyswisseph is not installed. "
            "Run: pip install pyswisseph==2.10.3.2"
        )

    try:
        # Parse birth date/time
        year, month, day = map(int, birth_date.split("-"))
        hour, minute, second = map(int, birth_time.split(":"))

        # Validate input
        errors = validate_birth_data(
            year, month, day, hour, minute, second,
            latitude, longitude
        )
        if errors:
            raise ValueError(f"Birth data validation failed: {', '.join(errors)}")

        # Get timezone offset
        try:
            tz = pytz.timezone(timezone_str)
            birth_dt = tz.localize(dt(year, month, day, hour, minute, second))
            timezone_offset = birth_dt.utcoffset().total_seconds() / 3600
        except Exception as e:
            logger.warning(f"Timezone parsing failed, using UTC: {e}")
            timezone_offset = 0

        # Calculate Julian Day (UTC)
        jd = get_julian_day(year, month, day, hour, minute, second, timezone_offset)

        # Calculate planets
        planet_data = calculate_all_planets(jd)

        # Calculate asteroids (optional)
        asteroid_data = {}
        if include_asteroids:
            asteroid_data = calculate_asteroids(jd)

        # Calculate houses
        houses_data = calculate_houses(jd, latitude, longitude, house_system)

        # Calculate aspects
        all_planets = {**planet_data, **asteroid_data}
        aspects_list = calculate_aspects(planet_data)  # Only major planets for aspects

        # Build response
        chart = {
            "birth_data": {
                "date": birth_date,
                "time": birth_time,
                "timezone": timezone_str,
                "timezone_offset": timezone_offset,
                "city": birth_city,
                "latitude": latitude,
                "longitude": longitude,
                "coordinates": format_coordinate(longitude, latitude),
            },
            "julian_day": round(jd, 6),
            "planet_data": planet_data,
            "asteroid_data": asteroid_data if include_asteroids else None,
            "houses": houses_data["houses"] if houses_data else None,
            "angles": houses_data["angles"] if houses_data else None,
            "house_system": houses_data["house_system"] if houses_data else None,
            "aspects": aspects_list,
            "calculated_at": datetime.utcnow().isoformat(),
        }

        logger.info(f"Chart calculated for {birth_city} ({latitude}, {longitude})")
        return chart

    except Exception as e:
        logger.error(f"Failed to calculate natal chart: {e}")
        raise


# =============================================================================
# BATCH CALCULATIONS
# =============================================================================

def calculate_transit_chart(
    natal_jd: float,
    transit_date: str,  # "YYYY-MM-DD"
) -> Dict:
    """
    Calculate transit chart for given date.

    Returns transit planet positions.
    """
    if not SWE_AVAILABLE:
        raise RuntimeError("pyswisseph is not installed. Run: pip install pyswisseph==2.10.3.2")
    try:
        year, month, day = map(int, transit_date.split("-"))
        transit_jd = swe.julday(year, month, day, 12)  # Noon UTC

        return {
            "date": transit_date,
            "julian_day": transit_jd,
            "planets": calculate_all_planets(transit_jd),
        }
    except Exception as e:
        logger.error(f"Failed to calculate transit chart: {e}")
        raise


# =============================================================================
# EPHEMERIS INFO
# =============================================================================

def get_ephemeris_info() -> Dict:
    """Get information about ephemeris library."""
    return {
        "library": "pyswisseph",
        "available": SWE_AVAILABLE,
        "version": swe.version() if SWE_AVAILABLE else None,
        "date_range": "4000 BCE to 5400 CE",
        "precision": "±0.01 arc seconds",
        "planets_supported": list(PLANETS.values()),
        "asteroids_supported": list(ASTEROIDS.values()),
        "house_systems": list(HOUSE_SYSTEMS.values()),
    }
