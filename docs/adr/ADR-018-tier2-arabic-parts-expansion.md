# ADR-018: Tier 2 Arabic Parts Expansion (30+ Additional Points)

**Date:** 2026-07-19  
**Status:** PENDING IMPLEMENTATION  
**Decision Maker:** Luis Alfonso (Sponsor)  
**Stakeholders:** Astro team, Backend (algorithms), QA (validation)

---

## Context

Phase 1 implemented 5 essential Arabic Parts:
- Part of Fortune (PF) — destiny, life direction
- Part of Spirit (PS) — will, consciousness
- Part of Eros — passion, sexuality
- Part of Victory — success, achievements
- Part of Nemesis — obstacles, shadow

**Professional astrology** requires 30-40 additional parts for nuanced interpretation:
- Career parts (Part of Career, Part of Work, Part of Advancement)
- Relationship parts (Part of Marriage, Part of Love, Part of Divorce)
- Health parts (Part of Illness, Part of Healing, Part of Longevity)
- Financial parts (Part of Wealth, Part of Loss, Part of Poverty)
- Spiritual parts (Part of Religion, Part of Oath, Part of Monastery)
- Additional tier: Parts of Valour, Sickness, Surgery, Imprisonment, etc.

**Data Source:** Kepler 8.0 tables, Placidus manual, Sepharial's "The Science of the Zodiac"

---

## Requirements

### Tier 2 Parts (Target: 30 parts)

**Career & Achievement** (5 parts):
- Part of Career (Formula: ASC + MID - SUN, day chart)
- Part of Work (Formula: ASC + MC - MERCURY)
- Part of Advancement (Formula: ASC + JUPITER - SUN)
- Part of Honors (Formula: ASC + SATURN - MERCURY)
- Part of Glory (Formula: ASC + SUN - SATURN)

**Relationships & Love** (5 parts):
- Part of Marriage (Formula: ASC + VENUS - MOON, day/night different)
- Part of Love (Formula: ASC + MARS - VENUS)
- Part of Divorce (Formula: ASC + MARS - SATURN)
- Part of Conjugal Bliss (Formula: ASC + VENUS - MARS)
- Part of Union (Formula: ASC + NORTH NODE - MOON)

**Health & Longevity** (5 parts):
- Part of Illness (Formula: ASC + SATURN - SUN)
- Part of Healing (Formula: ASC + SUN - SATURN)
- Part of Surgery (Formula: ASC + MARS - SATURN)
- Part of Longevity (Formula: ASC + SATURN - MERCURY)
- Part of Vitality (Formula: ASC + SUN - MARS)

**Finance & Wealth** (5 parts):
- Part of Wealth (Formula: ASC + JUPITER - SATURN)
- Part of Loss (Formula: ASC + SATURN - JUPITER)
- Part of Poverty (Formula: ASC + SATURN - VENUS)
- Part of Profit (Formula: ASC + MERCURY - SATURN)
- Part of Inheritance (Formula: ASC + 8th HOUSE - MOON)

**Spiritual & Mystical** (5 parts):
- Part of Religion (Formula: ASC + JUPITER - SUN)
- Part of Oath (Formula: ASC + MERCURY - NEPTUNE)
- Part of Treachery (Formula: ASC + NEPTUNE - MERCURY)
- Part of Captivity (Formula: ASC + SATURN - VENUS)
- Part of Peril (Formula: ASC + MARS - MERCURY)

**Additional** (5 parts):
- Part of Valour (Formula: ASC + MARS - SATURN)
- Part of Persecution (Formula: ASC + SATURN - MARS)
- Part of Sickness (Formula: ASC + 6th CUSP - SUN)
- Part of Death (Formula: ASC + 8th CUSP - MOON)
- Part of Children (Formula: ASC + JUPITER - VENUS)

**Total: 30 parts + Chiron (optional) = 31 tracked points**

### Database Schema Changes

Add to `Chart` model:
```python
arabic_parts_tier1: dict[str, Optional[float]]  # 5 essential + Chiron
arabic_parts_tier2: dict[str, Optional[float]]  # 30 additional
tier2_version: Optional[str]  # e.g., "placidus_30_2026"
```

Add migration: `002_add_tier2_arabic_parts.py`

### API Contract

```
GET /api/v1/charts/{id}
{
  "arabic_parts": { ... },  # Tier 1 (Phase 1)
  "arabic_parts_tier2": {
    "Part_of_Career": 125.34,
    "Part_of_Marriage": 210.45,
    ...
  },
  "tier2_version": "placidus_30_2026"
}
```

Optional query param:
```
GET /api/v1/charts/{id}?include_tier2=true
```

---

## Decision

### Implementation Approach

**Phasing:**
- **Phase 3.1** (Week 1): Extract Tier 2 formulas, validate against Kepler
- **Phase 3.2** (Week 2): Implement Tier 2 calculation service
- **Phase 3.3** (Week 3): Database migration, API update
- **Phase 3.4** (Week 4): Frontend display (optional chart detail view)

**Validation Strategy:**
1. Calculate for reference chart (Luis Alfonso, 17/11/1970, 17:02, Caracas)
2. Cross-check against Kepler 8.0 ephemeris output
3. Tolerance: ±0.05° (same as Tier 1)
4. Document discrepancies (if any) as "known deviations"

**Code Organization:**
- New file: `backend/services_arabic_parts_tier2.py`
- Import in `services_ephemeris.py`
- Add optional calculation flag to `ephemeris_service.calculate_birth_chart()`

---

## Consequences

### Pros
✅ Professional-grade astrology coverage (30 additional points)  
✅ Differentiation: few platforms offer this level of detail  
✅ Enables richer AI interpretations (more data → better analysis)  
✅ Supports advanced users (serious astrology practitioners)  
✅ Monetizable (Tier 2 access could be premium feature)  

### Cons
⚠️ Formula validation requires extensive reference data  
⚠️ ~15-20% performance impact per chart calculation  
⚠️ Complexity: day/night formulas, house-based calculations  
⚠️ Maintenance burden: formulas must match Placidus standard  

---

## Alternative Approaches Considered

### Option A: Hardcoded formulas (chosen)
- ✅ Fast, deterministic
- ⚠️ Hard to update if standards change

### Option B: Configurable formula registry
- ✅ Flexible, extensible
- ⚠️ Over-engineered for current scope

### Option C: External API (Kepler cloud)
- ✅ Always accurate
- ⚠️ Vendor lock-in, latency, cost

**Chosen:** Option A (hardcoded, with version tracking)

---

## Related Decisions

- [[ADR-012-arabic-parts-tier1]]: Established Tier 1 foundation
- [[ADR-017-chart-visualization-strategy]]: Visualizes all parts (Tier 1 + 2)
- [[ADR-014-dual-zodiac-system]]: Applies to Tier 2 as well

---

## Next Steps

1. Research Kepler 8.0 source code / Placidus manual for exact formulas
2. Create validation suite (30 parts × 3 test cases = 90 assertions)
3. Implement `services_arabic_parts_tier2.py`
4. Migrate database (add Tier 2 columns)
5. Update `/api/v1/charts` endpoint
6. Test end-to-end with reference data
7. Frontend: optional expandable "Advanced Parts" section
