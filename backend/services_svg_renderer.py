"""
SVG Renderer: Generate Kepler-style natal chart wheels (SVG format)

Produces professional astrology charts matching Kepler 8.0 / Astro.com style:
- 12-circle zodiac wheel
- Planets positioned by longitude
- House cusps (I-XII) + ASC + MC
- Aspect lines (color-coded by type)
- Arabic Parts symbols (Tier 1)

Usage:
    renderer = SVGRenderer()
    svg_xml = renderer.render(chart_data)
    # Returns: raw SVG string
"""

import math
from typing import Dict, Any, Optional, List, Tuple
import svgwrite
from svgwrite import cm, mm


class SVGRenderer:
    """Generates professional Kepler-style natal chart SVG wheels"""

    # SVG Canvas size (fixed 500×500 px)
    CANVAS_SIZE = 500
    CENTER = CANVAS_SIZE / 2

    # Ring radiuses (from center, in px)
    RADIUS_OUTER_ZODIAC = 220  # Zodiac signs ring
    RADIUS_PLANETS = 180  # Planets positioned here
    RADIUS_HOUSES = 160  # House cusps ring
    RADIUS_ASPECTS = 140  # Aspect lines inner boundary
    RADIUS_CENTER_CIRCLE = 20  # Central circle (degrees, planets)

    # Colors (Kepler-style)
    COLOR_ZODIAC = "#333333"  # Dark gray
    COLOR_PLANETS = "#000000"  # Black
    COLOR_HOUSES = "#666666"  # Medium gray
    COLOR_ASPECTS = {
        "conjunction": "#FF0000",  # Red (0°)
        "sextile": "#00AA00",  # Green (60°)
        "square": "#FF6600",  # Orange (90°)
        "trine": "#0066FF",  # Blue (120°)
        "opposition": "#FF0000",  # Red (180°)
    }
    COLOR_ARABIC_PARTS = "#9933CC"  # Purple

    # Planet glyphs (Unicode symbols)
    PLANET_GLYPHS = {
        "sun": "☉",
        "moon": "☽",
        "mercury": "☿",
        "venus": "♀",
        "mars": "♂",
        "jupiter": "♃",
        "saturn": "♄",
        "uranus": "♅",
        "neptune": "♆",
        "pluto": "♇",
    }

    # Zodiac signs
    ZODIAC_SIGNS = [
        ("Aries", "♈"),
        ("Taurus", "♉"),
        ("Gemini", "♊"),
        ("Cancer", "♋"),
        ("Leo", "♌"),
        ("Virgo", "♍"),
        ("Libra", "♎"),
        ("Scorpio", "♏"),
        ("Sagittarius", "♐"),
        ("Capricorn", "♑"),
        ("Aquarius", "♒"),
        ("Pisces", "♓"),
    ]

    def __init__(self):
        """Initialize SVG renderer"""
        self.dwg = None
        self.chart_data = None

    def render(self, chart_data: Dict[str, Any]) -> str:
        """
        Render chart data to SVG string

        Args:
            chart_data: Chart dict with planets, houses, aspects, arabic_parts

        Returns:
            SVG XML string (application/svg+xml)
        """
        self.chart_data = chart_data
        self.dwg = svgwrite.Drawing(
            size=(f"{self.CANVAS_SIZE}px", f"{self.CANVAS_SIZE}px")
        )
        self.dwg.viewbox(0, 0, self.CANVAS_SIZE, self.CANVAS_SIZE)

        # Draw layers (back to front)
        self._draw_background()
        self._draw_zodiac_ring()
        self._draw_house_cusps()
        self._draw_aspect_lines()
        self._draw_planets()
        self._draw_arabic_parts()
        self._draw_ascendant_midheaven()
        self._draw_degree_markers()
        self._draw_legend()

        return self.dwg.tostring()

    def _draw_background(self):
        """Draw white background + outer circle"""
        # Background
        self.dwg.add(
            self.dwg.rect(
                size=(f"{self.CANVAS_SIZE}px", f"{self.CANVAS_SIZE}px"),
                fill="white",
            )
        )

        # Outer circle (chart border)
        self.dwg.add(
            self.dwg.circle(
                center=(self.CENTER, self.CENTER),
                r=self.RADIUS_OUTER_ZODIAC + 10,
                fill="none",
                stroke=self.COLOR_ZODIAC,
                stroke_width=2,
            )
        )

    def _draw_zodiac_ring(self):
        """Draw zodiac signs wheel (Aries → Pisces, 0°-360°)"""
        # Zodiac circle
        self.dwg.add(
            self.dwg.circle(
                center=(self.CENTER, self.CENTER),
                r=self.RADIUS_OUTER_ZODIAC,
                fill="none",
                stroke=self.COLOR_ZODIAC,
                stroke_width=1,
            )
        )

        # Draw zodiac signs (every 30°)
        for i, (sign_name, sign_glyph) in enumerate(self.ZODIAC_SIGNS):
            angle_deg = i * 30 + 15  # Center of each sign
            angle_rad = math.radians(angle_deg - 90)  # -90 to start at top

            x = self.CENTER + self.RADIUS_OUTER_ZODIAC * math.cos(angle_rad)
            y = self.CENTER + self.RADIUS_OUTER_ZODIAC * math.sin(angle_rad)

            # Zodiac glyph
            text = self.dwg.text(
                sign_glyph,
                insert=(x, y),
                font_size="16px",
                text_anchor="middle",
                dominant_baseline="central",
                fill=self.COLOR_ZODIAC,
            )
            self.dwg.add(text)

            # Sign number label (1, 2, 3, ..., 12)
            label_rad = math.radians(angle_deg - 90)
            label_x = (
                self.CENTER + (self.RADIUS_OUTER_ZODIAC - 30) * math.cos(label_rad)
            )
            label_y = (
                self.CENTER + (self.RADIUS_OUTER_ZODIAC - 30) * math.sin(label_rad)
            )
            label_text = self.dwg.text(
                str(i + 1),
                insert=(label_x, label_y),
                font_size="10px",
                text_anchor="middle",
                fill=self.COLOR_ZODIAC,
            )
            self.dwg.add(label_text)

    def _draw_degree_markers(self):
        """Draw degree markers every 10° around the wheel"""
        for deg in range(0, 360, 10):
            angle_rad = math.radians(deg - 90)

            # Inner point (at radius 150)
            x1 = self.CENTER + 150 * math.cos(angle_rad)
            y1 = self.CENTER + 150 * math.sin(angle_rad)

            # Outer point (at radius 160)
            x2 = self.CENTER + 160 * math.cos(angle_rad)
            y2 = self.CENTER + 160 * math.sin(angle_rad)

            # Draw marker line
            self.dwg.add(
                self.dwg.line(
                    (x1, y1),
                    (x2, y2),
                    stroke=self.COLOR_ZODIAC,
                    stroke_width=1,
                )
            )

    def _draw_house_cusps(self):
        """Draw house cusp lines (I-XII) radiating from center"""
        houses = self.chart_data.get("houses", {})
        if not houses:
            return

        # Extract house longitudes from "cusps" or direct house dict
        if "cusps" in houses:
            house_cusps = houses["cusps"]
        else:
            house_cusps = houses

        for i in range(1, 13):
            house_key = f"house_{i}" if f"house_{i}" in house_cusps else f"House_{i}"
            if house_key not in house_cusps:
                continue

            house_lng = house_cusps[house_key].get("longitude", 0)
            angle_rad = math.radians(house_lng - 90)

            # Radial line from inner circle to outer circle
            x1 = self.CENTER + self.RADIUS_CENTER_CIRCLE * math.cos(angle_rad)
            y1 = self.CENTER + self.RADIUS_CENTER_CIRCLE * math.sin(angle_rad)

            x2 = self.CENTER + self.RADIUS_OUTER_ZODIAC * math.cos(angle_rad)
            y2 = self.CENTER + self.RADIUS_OUTER_ZODIAC * math.sin(angle_rad)

            self.dwg.add(
                self.dwg.line(
                    (x1, y1),
                    (x2, y2),
                    stroke=self.COLOR_HOUSES,
                    stroke_width=0.5,
                    stroke_dasharray="2,2",
                )
            )

            # House number label (I-XII)
            label_radius = 175
            label_x = self.CENTER + label_radius * math.cos(angle_rad)
            label_y = self.CENTER + label_radius * math.sin(angle_rad)

            roman_numerals = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]
            label = roman_numerals[i - 1]

            text = self.dwg.text(
                label,
                insert=(label_x, label_y),
                font_size="9px",
                text_anchor="middle",
                dominant_baseline="central",
                fill=self.COLOR_HOUSES,
            )
            self.dwg.add(text)

    def _draw_planets(self):
        """Draw planets positioned by longitude"""
        planets = self.chart_data.get("planets", {})
        if not planets:
            return

        for planet_name, planet_data in planets.items():
            if planet_name not in self.PLANET_GLYPHS:
                continue

            longitude = planet_data.get("longitude", 0)
            retrograde = planet_data.get("retrograde", False)

            angle_rad = math.radians(longitude - 90)

            # Position planet on wheel
            x = self.CENTER + self.RADIUS_PLANETS * math.cos(angle_rad)
            y = self.CENTER + self.RADIUS_PLANETS * math.sin(angle_rad)

            # Planet glyph
            glyph = self.PLANET_GLYPHS[planet_name]
            text = self.dwg.text(
                glyph,
                insert=(x, y),
                font_size="14px",
                text_anchor="middle",
                dominant_baseline="central",
                fill=self.COLOR_PLANETS,
            )
            self.dwg.add(text)

            # Retrograde indicator (small "R")
            if retrograde:
                ret_text = self.dwg.text(
                    "R",
                    insert=(x + 8, y + 8),
                    font_size="8px",
                    fill="red",
                )
                self.dwg.add(ret_text)

    def _draw_aspect_lines(self):
        """Draw aspect lines between planets (color-coded)"""
        aspects = self.chart_data.get("aspects", [])
        planets = self.chart_data.get("planets", {})

        if not aspects or not planets:
            return

        for aspect in aspects:
            planet1 = aspect.get("planet1")
            planet2 = aspect.get("planet2")
            aspect_type = aspect.get("aspect", "conjunction")

            if planet1 not in planets or planet2 not in planets:
                continue

            # Get planet positions
            lng1 = planets[planet1].get("longitude", 0)
            lng2 = planets[planet2].get("longitude", 0)

            angle1_rad = math.radians(lng1 - 90)
            angle2_rad = math.radians(lng2 - 90)

            x1 = self.CENTER + self.RADIUS_ASPECTS * math.cos(angle1_rad)
            y1 = self.CENTER + self.RADIUS_ASPECTS * math.sin(angle1_rad)

            x2 = self.CENTER + self.RADIUS_ASPECTS * math.cos(angle2_rad)
            y2 = self.CENTER + self.RADIUS_ASPECTS * math.sin(angle2_rad)

            # Aspect line (color-coded)
            color = self.COLOR_ASPECTS.get(aspect_type, "#999999")
            line = self.dwg.line(
                (x1, y1),
                (x2, y2),
                stroke=color,
                stroke_width=1.5,
                opacity=0.6,
            )
            self.dwg.add(line)

    def _draw_ascendant_midheaven(self):
        """Draw ASC and MC labels"""
        houses = self.chart_data.get("houses", {})
        if not houses:
            return

        # Ascendant
        asc = houses.get("ascendant", {})
        asc_lng = asc.get("longitude", 0)
        asc_rad = math.radians(asc_lng - 90)

        asc_x = self.CENTER + 195 * math.cos(asc_rad)
        asc_y = self.CENTER + 195 * math.sin(asc_rad)

        asc_text = self.dwg.text(
            "ASC",
            insert=(asc_x, asc_y),
            font_size="10px",
            font_weight="bold",
            text_anchor="middle",
            fill=self.COLOR_PLANETS,
        )
        self.dwg.add(asc_text)

        # Midheaven
        mc = houses.get("midheaven", {})
        mc_lng = mc.get("longitude", 0)
        mc_rad = math.radians(mc_lng - 90)

        mc_x = self.CENTER + 195 * math.cos(mc_rad)
        mc_y = self.CENTER + 195 * math.sin(mc_rad)

        mc_text = self.dwg.text(
            "MC",
            insert=(mc_x, mc_y),
            font_size="10px",
            font_weight="bold",
            text_anchor="middle",
            fill=self.COLOR_PLANETS,
        )
        self.dwg.add(mc_text)

    def _draw_arabic_parts(self):
        """Draw Arabic Parts (Tier 1) as symbols"""
        arabic_parts = self.chart_data.get("arabic_parts", {})
        if not arabic_parts:
            return

        # Part symbols
        part_symbols = {
            "Part_of_Fortune": "✦",
            "Part_of_Spirit": "✥",
            "Part_of_Eros": "⬤",
            "Part_of_Victory": "◆",
            "Part_of_Nemesis": "✢",
            "Chiron": "⟳",
        }

        offset = 0
        for part_name, part_lng in arabic_parts.items():
            if part_lng is None or part_name not in part_symbols:
                continue

            angle_rad = math.radians(part_lng - 90)

            # Position on inner wheel (slightly offset from planets)
            x = self.CENTER + (self.RADIUS_PLANETS - 30 - offset * 8) * math.cos(
                angle_rad
            )
            y = self.CENTER + (self.RADIUS_PLANETS - 30 - offset * 8) * math.sin(
                angle_rad
            )

            symbol = part_symbols[part_name]
            text = self.dwg.text(
                symbol,
                insert=(x, y),
                font_size="10px",
                text_anchor="middle",
                dominant_baseline="central",
                fill=self.COLOR_ARABIC_PARTS,
            )
            self.dwg.add(text)

            offset += 1

    def _draw_legend(self):
        """Draw legend in bottom-right corner"""
        legend_x = self.CANVAS_SIZE - 100
        legend_y = self.CANVAS_SIZE - 60

        # Background box
        self.dwg.add(
            self.dwg.rect(
                (legend_x - 10, legend_y - 10),
                (95, 55),
                fill="white",
                stroke=self.COLOR_ZODIAC,
                stroke_width=0.5,
            )
        )

        # Legend text
        legend_items = [
            ("Conjunction", "#FF0000"),
            ("Sextile", "#00AA00"),
            ("Square", "#FF6600"),
            ("Trine", "#0066FF"),
            ("Opposition", "#FF0000"),
        ]

        for i, (label, color) in enumerate(legend_items[:3]):  # Show first 3
            y = legend_y + i * 12

            # Color dot
            self.dwg.add(
                self.dwg.circle(
                    center=(legend_x, y), r=2, fill=color, opacity=0.6
                )
            )

            # Label
            text = self.dwg.text(
                label,
                insert=(legend_x + 8, y),
                font_size="8px",
                dominant_baseline="central",
                fill=self.COLOR_ZODIAC,
            )
            self.dwg.add(text)


# Singleton instance
svg_renderer = SVGRenderer()
