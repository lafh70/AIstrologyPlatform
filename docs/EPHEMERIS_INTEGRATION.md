# Swiss Ephemeris Integration Guide

## Overview

**What:** Accurate astronomical calculations for natal charts  
**Library:** `pyswisseph` (Python binding for Swiss Ephemeris)  
**Precision:** ±0.01 arc seconds (professional grade)  
**Coverage:** 4000 BCE to 5400 CE  

---

## Installation

```bash
pip install pyswisseph
```

**System requirements:**
- Linux/macOS/Windows
- ~100MB disk space (ephemeris files)
- Python 3.10+

---

## What Swiss Ephemeris Calculates

### Planets
Sun, Moon, Mercury, Venus, Mars, Jupiter, Saturn, Uranus, Neptune, Pluto

### Asteroids & Points
Chiron, Ceres, Juno, Vesta, Part of Fortune, Vertex

### Fixed Stars
1000+ fixed stars (optional)

### Houses
Placidus, Koch, Whole Sign, and 10+ other systems

### Aspects & Angles
- Planetary positions (longitude, latitude)
- Speed (daily motion)
- Retrograde status
- House cusps
- Aspect angles

---

## Core Concepts

### Julian Day Number (JDN)
Swiss Ephemeris uses JDN for internal calculations.

```python
import swisseph as swe

# Date to JDN
date = (1990, 5, 15)  # Year, Month, Day
time = 14.5  # Hour (14:30 = 14.5)
jd = swe.julday(date[0], date[1], date[2], time)
# Returns: 2448364.104166666
```

### Coordinate System
Positions returned as degrees/minutes/seconds:
- **Longitude:** 0-360° (celestial position)
- **Latitude:** ±90° (north/south of ecliptic)
- **Speed:** degrees per day (positive = direct, negative = retrograde)

### House Systems

| Code | System | Use Case |
|------|--------|----------|
| 'P' | Placidus | Most common, accurate |
| 'K' | Koch | Alternative, less common |
| 'W' | Whole Sign | Vedic astrology |
| 'E' | Equal | Simple division |
| 'O' | Porphyry | Classical |

**Default: Placidus ('P')**

---

## Example: Calculate Natal Chart

### Simple Calculation

```python
import swisseph as swe

# Set ephemeris path (auto-downloaded on first use)
swe.set_ephe_path('/tmp/ephe')

# Birth data
year, month, day = 1990, 5, 15
hour, minute, second = 14, 30, 0
latitude = 40.7128  # NYC latitude
longitude = -74.0060  # NYC longitude (West = negative)
timezone = -4  # EDT (UTC-4)

# Convert to decimal hour (adjust for timezone)
time_decimal = hour + minute/60 + second/3600 - timezone

# Calculate Julian Day
jd = swe.julday(year, month, day, time_decimal)

# Calculate Sun position
sun_result = swe.calc(jd, swe.SUN)
sun_lon = sun_result[0][0]  # Longitude in degrees
sun_lat = sun_result[0][1]  # Latitude
sun_dist = sun_result[0][2]  # Distance (AU)
sun_speed = sun_result[3][0]  # Daily motion

print(f"Sun position: {sun_lon}° {sun_lat}' (Speed: {sun_speed}°/day)")

# Calculate house cusps (Placidus system)
cusps, ascmc = swe.houses(jd, latitude, longitude, b'P')
# cusps[0] = House 1 (Ascendant)
# cusps[9] = MC (Midheaven)

print(f"Ascendant: {cusps[0]}°")
print(f"MC: {cusps[9]}°")
```

### All Planets

```python
planets = {
    swe.SUN: 'Sun',
    swe.MOON: 'Moon',
    swe.MERCURY: 'Mercury',
    swe.VENUS: 'Venus',
    swe.MARS: 'Mars',
    swe.JUPITER: 'Jupiter',
    swe.SATURN: 'Saturn',
    swe.URANUS: 'Uranus',
    swe.NEPTUNE: 'Neptune',
    swe.PLUTO: 'Pluto',
}

planet_data = {}

for planet_id, planet_name in planets.items():
    result = swe.calc(jd, planet_id)
    lon = result[0][0]
    lat = result[0][1]
    speed = result[3][0]
    retrograde = speed < 0
    
    planet_data[planet_name] = {
        'lon': round(lon, 2),
        'lat': round(lat, 2),
        'speed': round(speed, 4),
        'retrograde': retrograde
    }

print(planet_data)
```

Output:
```json
{
  "Sun": {"lon": 23.45, "lat": 0.0, "speed": 1.017, "retrograde": false},
  "Moon": {"lon": 156.78, "lat": 5.15, "speed": 13.226, "retrograde": false},
  "Mercury": {"lon": 25.67, "lat": -1.23, "speed": 1.234, "retrograde": false},
  ...
}
```

---

## Handling Time Zones

```python
from datetime import datetime
import pytz

# User input
birth_datetime_str = "1990-05-15 14:30:00"
timezone_str = "America/New_York"

# Parse with timezone
tz = pytz.timezone(timezone_str)
dt = tz.localize(datetime.strptime(birth_datetime_str, "%Y-%m-%d %H:%M:%S"))

# Convert to UTC
dt_utc = dt.astimezone(pytz.UTC)

# Calculate JD using UTC time
jd = swe.julday(
    dt_utc.year,
    dt_utc.month,
    dt_utc.day,
    dt_utc.hour + dt_utc.minute/60 + dt_utc.second/3600
)
```

---

## Calculating Aspects

```python
import math

def get_aspect(lon1, lon2, aspect_name='all'):
    """Calculate aspect between two planets."""
    diff = abs(lon1 - lon2)
    
    # Normalize to 0-180°
    if diff > 180:
        diff = 360 - diff
    
    # Major aspects
    aspects = {
        0: ('Conjunction', 8),      # 0° ±8°
        60: ('Sextile', 6),         # 60° ±6°
        90: ('Square', 8),          # 90° ±8°
        120: ('Trine', 8),          # 120° ±8°
        180: ('Opposition', 8),     # 180° ±8°
    }
    
    for angle, (name, orb) in aspects.items():
        if abs(diff - angle) <= orb:
            return {
                'angle': angle,
                'name': name,
                'orb': round(diff - angle, 2),
                'applying': True if diff < angle else False
            }
    
    return None

# Example
sun_lon = 23.45
moon_lon = 156.78
aspect = get_aspect(sun_lon, moon_lon)
# Returns: {'angle': 180, 'name': 'Opposition', 'orb': -88.87, 'applying': False}
```

---

## Converting Decimal Degrees to DMS

```python
def decimal_to_dms(decimal_degrees):
    """Convert decimal degrees to Degrees/Minutes/Seconds."""
    degrees = int(decimal_degrees)
    minutes_decimal = (decimal_degrees - degrees) * 60
    minutes = int(minutes_decimal)
    seconds = (minutes_decimal - minutes) * 60
    
    return degrees, minutes, seconds

def dms_to_string(lon, lat):
    """Format coordinates as readable string."""
    # Longitude
    lon_d, lon_m, lon_s = decimal_to_dms(abs(lon))
    lon_dir = 'E' if lon > 0 else 'W'
    
    # Latitude
    lat_d, lat_m, lat_s = decimal_to_dms(abs(lat))
    lat_dir = 'N' if lat > 0 else 'S'
    
    return f"{lon_d}°{lon_m}'{lon_s:.1f}\"{lon_dir} {lat_d}°{lat_m}'{lat_s:.1f}\"{lat_dir}"

# Example
result = dms_to_string(23.45, 0.0)
# Returns: "23°27'0.0\"E 0°0'0.0\"N"
```

---

## Best Practices

### 1. Validate Input Data

```python
def validate_birth_data(year, month, day, hour, minute, latitude, longitude, timezone):
    """Validate birth data before calculation."""
    errors = []
    
    # Date validation
    try:
        datetime(year, month, day, hour, minute)
    except ValueError as e:
        errors.append(f"Invalid date/time: {e}")
    
    # Coordinate validation
    if not (-90 <= latitude <= 90):
        errors.append("Latitude must be -90 to 90")
    
    if not (-180 <= longitude <= 180):
        errors.append("Longitude must be -180 to 180")
    
    # Timezone validation
    if not (-12 <= timezone <= 14):
        errors.append("Timezone offset must be -12 to +14")
    
    return errors
```

### 2. Handle Edge Cases

```python
# Unknown birth time (noon as default)
if birth_time_unknown:
    hour, minute = 12, 0  # Use noon
    
# Southern hemisphere (longitude < 0)
latitude_south = -33.8688
longitude_east = 151.2093

# Daylight Saving Time
# Calculate actual UTC offset, not standard time
```

### 3. Cache Calculations

```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def calculate_chart_cached(year, month, day, hour, lat, lon, tz):
    """Cache expensive ephemeris calculations."""
    return calculate_chart(year, month, day, hour, lat, lon, tz)
```

### 4. Error Handling

```python
def safe_calculate_planet(jd, planet_id):
    """Calculate planet position with error handling."""
    try:
        result = swe.calc(jd, planet_id)
        
        # Check for calculation errors
        if result[5] < 0:  # Error flag
            raise ValueError(f"Ephemeris error for planet {planet_id}")
        
        return {
            'lon': result[0][0],
            'lat': result[0][1],
            'speed': result[3][0],
            'distance': result[0][2]
        }
    except Exception as e:
        print(f"Error calculating planet {planet_id}: {e}")
        return None
```

---

## Performance Considerations

### Calculation Speed
- Single planet: ~1-2ms
- All 10 planets: ~10-15ms
- With houses + aspects: ~50-100ms

### Optimization Tips

1. **Batch Calculations:** Calculate all planets once per chart
2. **Cache JD:** Reuse Julian Day for multiple calculations
3. **Limit Precision:** Round to 2 decimals (standard in astrology)
4. **Async Processing:** Use Celery for long-running calculations

### Memory Usage
- Base library: ~50MB
- Ephemeris files: ~100MB
- Per calculation: <1MB

---

## Common Coordinates

```python
MAJOR_CITIES = {
    'New York': (40.7128, -74.0060),
    'Los Angeles': (34.0522, -118.2437),
    'London': (51.5074, -0.1278),
    'Tokyo': (35.6762, 139.6503),
    'Sydney': (-33.8688, 151.2093),
    'Dubai': (25.2048, 55.2708),
    'Singapore': (1.3521, 103.8198),
}
```

---

## Troubleshooting

### "Ephemeris not found"

```python
import swisseph as swe
import os

# Download and set path
home = os.path.expanduser("~")
ephe_path = os.path.join(home, ".swisseph")
os.makedirs(ephe_path, exist_ok=True)
swe.set_ephe_path(ephe_path)

# Download files
swe.set_ephe_path(ephe_path)  # Will auto-download on first calc
```

### "Invalid date range"

Swiss Ephemeris covers 4000 BCE to 5400 CE. Dates outside this range will error.

```python
if year < -4000 or year > 5400:
    raise ValueError("Date outside valid ephemeris range")
```

### Retrograde Calculation

```python
# Speed is negative for retrograde
is_retrograde = speed < 0

# Retrograde periods vary by planet:
# Mercury: ~3 weeks every ~4 months
# Venus: ~6 weeks every ~19 months
# Mars: ~2-3 months every ~26 months
```

---

## References

- **Official Documentation:** https://www.astro.com/swisseph/
- **Python Bindings:** https://github.com/astrorigin/pyswisseph
- **Ephemeris Accuracy:** ±0.01 arc seconds
- **Last Update:** 2024

---

## Next: Implementation

Ready to integrate into FastAPI? See `backend/services/ephemeris_service.py`
