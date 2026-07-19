# ADR-017: Chart Visualization Strategy (Kepler-Style SVG Wheel)

**Date:** 2026-07-19  
**Status:** PENDING IMPLEMENTATION  
**Decision Maker:** Luis Alfonso (Sponsor)  
**Stakeholders:** Frontend team, Backend (API), AI (interpretations)

---

## Context

Phase 1 (Arabic Parts) is complete and tested. Users can now create natal charts with:
- 5 essential Arabic Parts (Fortune, Spirit, Eros, Victory, Nemesis)
- Planets, houses, aspects, zodiac positions
- Dual zodiac support (tropical + sidereal)

**Gap:** No visual representation. Users see JSON data only.

**Goal:** Professional-grade chart visualization matching Kepler 8.0 / Astro.com style.

---

## Requirements

### Visual Requirements (Kepler-Style Wheel)
1. **12-circle design** (traditional natal chart):
   - Outer ring: Zodiac signs (Aries → Pisces) with degree markers
   - Middle rings: Planets positioned by longitude
   - Inner rings: House cusps (I-XII) + Ascendant (ASC) + Midheaven (MC)
   - Center: Core aspects (conjunction, opposition, trine, square, sextile)

2. **Data rendering**:
   - Glyphs for planets (☉ ☽ ☿ ♀ ♂ ♃ ♄ ♅ ♆ ♇)
   - Arabic Parts symbols (✦ for Part of Fortune, etc.)
   - House numbers (1-12)
   - Aspect lines (colored by type: red=square, green=trine, etc.)

3. **Interactivity** (Phase 2 scope):
   - Export to PNG (via canvas render) + SVG (raw XML)
   - No click handlers or tooltips (keep Phase 2 simple)

### Backend Requirements
- `/api/v1/charts/{id}/svg` → Returns raw SVG XML
- `/api/v1/charts/{id}/png` → Returns PNG binary
- Chart data endpoint already exists (Phase 1): `/api/v1/charts/{id}`

### Frontend Requirements
- React component: `ChartWheel.tsx` (SVG rendering)
- Export component: `ExportChart.tsx` (PNG/SVG download)
- Page: `/dashboard/chart/{id}` (display chart + interpretations)

### AI Integration (Phase 2)
- Show AI interpretations below wheel
- Content: "Chart Analysis" from Interpretation model (Phase 1 exists)
- Providers: OpenAI or Anthropic (user configurable)
- Tone: Professional, astrological terminology, 200-300 words

---

## Decision

### Technology Stack

| Layer | Technology | Why |
|---|---|---|
| **SVG** | D3.js or react-vis | D3 = professional, Vis = simpler learning curve |
| **Export PNG** | html2canvas + jszip | Lightweight, client-side, no server overhead |
| **Export SVG** | Native fetch + blob download | Pure JS, no dependencies |
| **AI Interpretations** | Existing endpoints (Phase 1) | Reuse Interpretation model |

### Phasing

**Phase 2.1** (Week 1):
- Backend SVG endpoint (generates raw SVG from chart data)
- Frontend SVG component (D3-based wheel)
- Basic export (download SVG)

**Phase 2.2** (Week 2):
- PNG export (html2canvas)
- AI interpretations display
- Page styling + responsiveness

---

## Consequences

### Pros
✅ Professional visual identity (matches Kepler/Astro.com)  
✅ Differentiator from competitors (free platforms have no visuals)  
✅ Marketable feature (shareable charts)  
✅ Reuses existing ephemeris data  
✅ AI interpretations add value over static visualization  

### Cons
⚠️ D3 learning curve (but justified for astrology domain)  
⚠️ SVG rendering can be slow for complex wheels (mitigated: one chart at a time)  
⚠️ Export functionality may have browser compatibility issues on mobile  

---

## Related Decisions

- [[ADR-012-arabic-parts-tier1]]: Calculates data fed to visualization
- [[ADR-014-dual-zodiac-system]]: Handles tropical/sidereal rendering
- ADR-018 (next): Tier 2 Arabic Parts (extends data to visualize)

---

## Next Steps

1. Implement backend SVG endpoint (D3 server-side rendering or client SVG generation)
2. Build React component with SVG rendering
3. Wire up export functionality
4. Integrate AI interpretations from existing endpoints
5. Test against reference charts (Kepler, Astro.com)
