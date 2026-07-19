# Architecture Summary: Phase 2 & Phase 3

**Date:** 2026-07-19  
**Architect:** Claude Code (Senior Solutions Architect)  
**Sponsor Decision:** Luis Alfonso (Tropical default + Kepler-style visualization + Tier 2 expansion)

---

## Vision

Transform AIstrologyPlatform from **data-only** to **professional-grade visualization + interpretation**.

```
Phase 1 (✅ Done)               Phase 2 (→ Visualization)        Phase 3 (→ Expansion)
┌─────────────────────┐        ┌──────────────────────┐         ┌──────────────────────┐
│ Core Calculation    │        │ Visual Representation│         │ Advanced Analytics  │
├─────────────────────┤        ├──────────────────────┤         ├──────────────────────┤
│ • 5 Arabic Parts    │   →    │ • Kepler-style wheel │    →   │ • 30 Tier 2 parts   │
│ • Birth chart data  │        │ • PNG/SVG export     │        │ • Career/love/health│
│ • Dual zodiac       │        │ • AI interpretations │        │ • 99% astrology cov │
│ • Validation ±0.05°│        │ • Responsive UI      │        │ • Professional users│
└─────────────────────┘        └──────────────────────┘         └──────────────────────┘
```

---

## Phase 2: Chart Visualization (Kepler-Style)

### What Gets Built

**Backend:**
- `services_svg_renderer.py` — Generates professional Kepler wheel SVG
- `/api/v1/charts/{id}/svg` — Serves raw SVG (application/svg+xml)
- `/api/v1/charts/{id}/png` — Serves PNG (via html2canvas, client-side)

**Frontend:**
- `ChartWheel.tsx` — React component rendering SVG wheel
- `ExportChart.tsx` — Download as SVG/PNG
- `ChartInterpretations.tsx` — Display AI analysis
- `app/dashboard/chart/[id]/page.tsx` — Full chart detail page

**Visual Elements:**
- 12-circle Kepler wheel (traditional natal chart style)
- Zodiac signs with degree markers (0°-360°)
- Planets with glyphs (☉ ☽ ☿ ♀ ♂ ♃ ♄ ♅ ♆ ♇)
- House cusps (I-XII) + ASC + MC
- Aspect lines (color-coded by type)
- Arabic Parts (Tier 1 only initially) with symbols

### Data Flow

```
User clicks "View Chart"
        ↓
   GET /api/v1/charts/{id}
        ↓
   ┌─────────────────────┐
   │ Chart Response:     │
   │ • planets {...}     │
   │ • houses {...}      │
   │ • aspects [...]     │
   │ • arabic_parts {...}│
   └─────────────────────┘
        ↓
   ChartWheel component
        ↓
   GET /api/v1/charts/{id}/svg
        ↓
   SVG Generator renders wheel
        ↓
   Display in browser + Export buttons
```

### Key Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| SVG Library | D3.js or custom math | Professional output, pixel-perfect |
| Export Format | SVG (backend) + PNG (client-side html2canvas) | Simple, no server overhead |
| AI Integration | Reuse Interpretation endpoints (Phase 1) | No new dependencies |
| House System | Placidus (from Phase 1) | Already implemented |
| Interaction | Export only (no click handlers) | Keep Phase 2 MVP simple |

### Timeline

| Week | Deliverable | Status |
|------|-------------|--------|
| Week 1 | Backend SVG service + Frontend component | READY |
| Week 2 | PNG export + AI display | READY |
| Week 3 | Integration testing + performance tuning | READY |

---

## Phase 3: Tier 2 Arabic Parts Expansion

### What Gets Built

**Backend:**
- `services_arabic_parts_tier2.py` — Calculates 30 additional Arabic Parts
- Alembic migration: `002_add_tier2_arabic_parts.py`
- Updated models & schemas
- `/api/v1/charts/{id}?include_tier2=true` — Opt-in calculation

**Database:**
- `charts.arabic_parts_tier2` — JSON column storing 30 parts
- `charts.tier2_version` — Version identifier (e.g., "placidus_30_2026")

**Frontend (Optional):**
- `ArabicPartsTier2Details.tsx` — Expandable section in chart detail view

### Tier 2 Parts Breakdown (30 parts total)

```
Career & Achievement (5)     Relationships & Love (5)
├─ Part of Career            ├─ Part of Marriage
├─ Part of Work              ├─ Part of Love
├─ Part of Advancement       ├─ Part of Divorce
├─ Part of Honors            ├─ Part of Conjugal Bliss
└─ Part of Glory             └─ Part of Union

Health & Longevity (5)       Finance & Wealth (5)
├─ Part of Illness           ├─ Part of Wealth
├─ Part of Healing           ├─ Part of Loss
├─ Part of Surgery           ├─ Part of Poverty
├─ Part of Longevity         ├─ Part of Profit
└─ Part of Vitality          └─ Part of Inheritance

Spiritual & Mystical (5)     Additional (5)
├─ Part of Religion          ├─ Part of Valour
├─ Part of Oath              ├─ Part of Persecution
├─ Part of Treachery         ├─ Part of Sickness
├─ Part of Captivity         ├─ Part of Death
└─ Part of Peril             └─ Part of Children
```

### Validation Strategy

1. **Extract formulas** from Kepler 8.0 / Placidus manual
2. **Document day/night variants** (some formulas differ)
3. **Create test suite** — 3-5 celebrity charts with known values
4. **Validate tolerance** — ±0.05° (same as Tier 1)
5. **Document any deviations** — Known issues tracked

### Timeline

| Week | Deliverable | Status |
|------|-------------|--------|
| Weeks 1-2 | Formula research + validation suite | PARALLEL with Phase 2.1-2.2 |
| Weeks 2-3 | Tier 2 calculation service | PARALLEL with Phase 2.3-2.4 |
| Week 3-4 | Database migration + API integration | PARALLEL with Phase 2.5 |
| Week 4 | Frontend (optional expandable section) | READY |

---

## Technology Stack (Phase 2 + Phase 3)

### Backend Additions

| Component | Technology | Why |
|-----------|-----------|-----|
| SVG Generation | D3.js or custom SVG math | Professional, scalable |
| PNG Export | html2canvas (client-side) | No server overhead, instant |
| Tier 2 Calculations | Python (dataclass + functions) | Consistent with Phase 1 |
| Validation | pytest + test fixtures | Reference-driven |

### Frontend Additions

| Component | Technology | Why |
|-----------|-----------|-----|
| Wheel Rendering | React + SVG | Client-side, fast |
| Export | html2canvas + native download | No external services |
| AI Display | Existing endpoints (Phase 1) | Reuse |
| Styling | Tailwind + CSS variables | Dark mode, responsive |

### Database Additions

```sql
-- Migration 002
ALTER TABLE charts ADD COLUMN arabic_parts_tier2 JSON;
ALTER TABLE charts ADD COLUMN tier2_version VARCHAR(255);
```

---

## Data Model Evolution

### Chart Schema (Phase 1 + Phase 2 + Phase 3)

```python
class Chart(Base):
    # Phase 1: Core data
    user_id: int
    chart_type: str  # "natal", "transit", etc.
    birth_date: datetime
    birth_time: str
    birth_location: str
    latitude: float
    longitude: float
    timezone: str
    house_system: str  # "placidus"
    
    # Phase 1: Calculations
    zodiac_system: ZodiacSystem  # "tropical" | "sidereal"
    ayanamsa_value: Optional[float]
    ephemeris_data: dict  # Full calculation output
    planet_data: dict  # Planets only
    houses: dict  # House cusps
    aspects: list  # Aspect data
    arabic_parts: dict  # Tier 1 (5 parts)
    
    # Phase 3: Expansion
    arabic_parts_tier2: Optional[dict]  # Tier 2 (30 parts, optional)
    tier2_version: Optional[str]  # e.g., "placidus_30_2026"
```

### API Response Evolution

```json
// Phase 1
GET /api/v1/charts/{id}
{
  "id": 123,
  "birth_date": "1970-11-17",
  "planets": {...},
  "houses": {...},
  "aspects": [...],
  "arabic_parts": {
    "Part_of_Fortune": 276.23,
    "Part_of_Spirit": 164.46,
    ...
  }
}

// Phase 2 (same chart endpoint, new SVG endpoint)
GET /api/v1/charts/{id}/svg
<svg viewBox="0 0 500 500" ... > ...</svg>

// Phase 3 (new optional Tier 2 data)
GET /api/v1/charts/{id}?include_tier2=true
{
  ... (all Phase 1 data) ...
  "arabic_parts_tier2": {
    "Part_of_Career": 125.34,
    "Part_of_Marriage": 210.45,
    ...
  },
  "tier2_version": "placidus_30_2026"
}
```

---

## Performance Considerations

### Calculation Time (Estimated)

| Operation | Time | Notes |
|-----------|------|-------|
| Phase 1 (5 Arabic Parts) | ~50ms | Current |
| Phase 2 (SVG rendering) | ~100ms | Client-side or server D3 |
| Phase 3 (30 Tier 2 parts) | ~200ms | Additional formulas |
| **Total (all)** | **~350ms** | Acceptable for SPA |

### Database Impact

| Column | Type | Size | Impact |
|--------|------|------|--------|
| arabic_parts | JSON | ~500 bytes | Minimal |
| arabic_parts_tier2 | JSON | ~2 KB | Minimal (optional) |
| tier2_version | VARCHAR(255) | ~50 bytes | Negligible |

### Optimization Strategy

1. **Lazy load Tier 2** — Only calculate if explicitly requested
2. **Cache SVG** — Store rendered SVG on first request, invalidate on chart update
3. **Batch exports** — Queue long-running PNG conversions (future optimization)

---

## Quality Assurance Strategy

### Unit Tests

- **Arabic Parts (Tier 1):** ✅ Already passing
- **Arabic Parts (Tier 2):** → 30 test cases, ±0.05° tolerance
- **SVG Generator:** → 10 test cases (structure, elements, positioning)
- **API Endpoints:** → 8 test cases (happy path, error cases)

### Integration Tests

- **End-to-end:** Create chart → Fetch data → Render SVG → Export PNG
- **Reference validation:** 5 celebrity charts vs Kepler/Astro.com
- **Browser testing:** Chrome, Safari, Firefox, mobile (Samsung, iPhone)

### Performance Testing

- **Load test:** 100 concurrent chart requests
- **Render time:** SVG generation < 200ms
- **Export time:** PNG download < 2 seconds

---

## Risks & Mitigation

| Risk | Impact | Mitigation |
|------|--------|-----------|
| **SVG rendering complexity** | Schedule slip | Use D3 library (proven, documented) |
| **Kepler formula discrepancies** | Validation failure | Research thoroughly, document deviations |
| **Mobile export issues** | Feature limitation | Test early, consider server-side PNG as fallback |
| **Performance degradation** | UX impact | Lazy-load Tier 2, profile & optimize |
| **Browser compatibility** | Limited reach | Test matrix early (Chrome, Safari, Firefox) |

---

## Success Metrics

| Metric | Target | Status |
|--------|--------|--------|
| Visual fidelity (Kepler match) | ±1° positioning | → MEASURABLE |
| Accuracy (Tier 1) | ±0.05° vs Astro.com | ✅ PROVEN (Phase 1) |
| Accuracy (Tier 2) | ±0.05° vs reference | → MEASURABLE |
| Chart load time | < 1s | → MEASURABLE |
| Export success rate | 100% | → MEASURABLE |
| Test coverage | > 85% | → MEASURABLE |
| User adoption (Tier 2) | > 30% of users | → MEASURABLE (later) |

---

## Decision Log

| Date | Decision | Rationale | Owner |
|------|----------|-----------|-------|
| 2026-07-19 | Proceed with Phase 2 + Phase 3 | Features > Infrastructure | Luis Alfonso |
| 2026-07-19 | Kepler-style visualization | Professional user expectation | Architecture |
| 2026-07-19 | Export only (no interactions Phase 2) | MVP scope, add later if needed | Architecture |
| 2026-07-19 | Client-side PNG export | Simplicity, no server overhead | Architecture |
| 2026-07-19 | Tier 2 optional (Placidus 30) | Extensibility, performance trade-off | Architecture |
| 2026-07-19 | ADR-017 & ADR-018 formalized | Documented decisions for team | Architecture |

---

## Next Steps (Immediate)

**This Week (2026-07-20):**
1. ✅ Approve ADR-017 & ADR-018
2. ✅ Approve PHASE2-PHASE3-IMPLEMENTATION-PLAN
3. → Begin Phase 2.1 (Backend SVG service)
4. → Begin Phase 3.1 (Formula research)

**By End of Week 1 (2026-07-26):**
- SVG generator prototype working
- React component rendering wheel
- Tier 2 formulas documented

**Decision Required:**
Should Tier 2 frontend display be included in Phase 3, or moved to Phase 4?

---

## Questions for Luis Alfonso

1. **Tier 2 frontend display:** Include in Phase 3 or defer?
2. **SVG library preference:** D3.js (professional, learning curve) or custom math (simpler)?
3. **Test data:** Do you have access to Kepler 8.0 charts for reference validation?
4. **User expectations:** Should non-Premium users see Tier 2 data (read-only), or Premium-only?

---

**Architecture Status:** ✅ **READY FOR IMPLEMENTATION**

All decisions documented, risks mitigated, success criteria clear.

Proceed to Phase 2.1 (Backend SVG) and Phase 3.1 (Formula research) **immediately**.
