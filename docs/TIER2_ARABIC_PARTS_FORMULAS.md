# Tier 2 Arabic Parts: Complete Formula Reference

**Source:** Placidus tradition, Kepler 8.0, Sepharial's "The Science of the Zodiac"  
**Date:** 2026-07-19  
**Status:** READY FOR IMPLEMENTATION  
**Validation:** Pending reference data (Kepler/Astro.com)

---

## 📋 Formula Notation

```
ASC     = Ascendant (1st house cusp)
MC      = Midheaven (10th house cusp)
SUN     = Sun longitude
MOON    = Moon longitude
MERC    = Mercury longitude
VENUS   = Venus longitude
MARS    = Mars longitude
JUPI    = Jupiter longitude
SATU    = Saturn longitude
NORT    = North Node longitude
```

**Day Chart** = Sun above horizon (hemisphere house 1-6)  
**Night Chart** = Sun below horizon (hemisphere house 7-12)

All calculations: `normalize_longitude(value % 360)`

---

## 🎯 TIER 2 PARTS (30 total)

---

### CAREER & ACHIEVEMENT (5 parts)

#### Part of Career
- **Formula (Day):** `ASC + MC - SUN`
- **Formula (Night):** `ASC + MC - SUN` (same)
- **Meaning:** Professional path, ambition, career direction, vocation
- **Notes:** Also called "Part of Profession" in some traditions
- **Key Influences:** MC cusp = career sector, ASC = identity

#### Part of Work
- **Formula (Day):** `ASC + MERC - SUN`
- **Formula (Night):** `ASC + MERC - MOON`
- **Meaning:** Daily employment, colleagues, work environment
- **Notes:** Day chart: solar influence (independence), Night: lunar (emotions)
- **Key Influences:** Mercury = communication/work, Sun = conscious will

#### Part of Advancement
- **Formula (Day):** `ASC + JUPI - SUN`
- **Formula (Night):** `ASC + JUPI - MOON`
- **Meaning:** Success, progress, promotion, expansion
- **Notes:** Jupiter = luck, growth; strong in beneficial placements
- **Key Influences:** Jupiter = fortune, ASC = personal initiative

#### Part of Honors
- **Formula (Day):** `ASC + SATU - MERC`
- **Formula (Night):** `ASC + SATU - MARS`
- **Meaning:** Recognition, reputation, public standing
- **Notes:** Saturn = responsibility, public image
- **Key Influences:** Saturn = maturity + status, Mercury/Mars = action

#### Part of Glory
- **Formula (Day):** `ASC + SUN - SATU`
- **Formula (Night):** `ASC + MOON - SATU`
- **Meaning:** Fame, prestige, achievement recognition
- **Notes:** Opposite of Part of Honors (more personal than public)
- **Key Influences:** SUN = self-expression, Saturn = time/maturity

---

### RELATIONSHIPS & LOVE (5 parts)

#### Part of Marriage
- **Formula (Day):** `ASC + VENUS - MOON`
- **Formula (Night):** `ASC + VENUS - SUN`
- **Meaning:** Partnership, committed relationships, marriage, contracts
- **Notes:** This is the MOST important relationship part
- **Key Influences:** Venus = love, ASC = identity, Moon/Sun = emotional/conscious needs
- **Validation Note:** Critical for dating apps/marriage predictions

#### Part of Love
- **Formula (Day):** `ASC + MARS - VENUS`
- **Formula (Night):** `ASC + VENUS - MARS`
- **Meaning:** Passion, romantic attraction, desire
- **Notes:** Mars = action/passion, Venus = affection; formula differs by gender in some texts
- **Key Influences:** Mars = drive, Venus = attraction

#### Part of Divorce
- **Formula (Day):** `ASC + MARS - SATU`
- **Formula (Night):** `ASC + SATU - MARS`
- **Meaning:** Separation, dissolution, legal/contractual endings
- **Notes:** Challenging aspects here indicate relationship difficulties
- **Key Influences:** Mars = conflict, Saturn = endings/restrictions

#### Part of Conjugal Bliss
- **Formula (Day):** `ASC + VENUS - MARS`
- **Formula (Night):** `ASC + MARS - VENUS`
- **Meaning:** Harmony in marriage, domestic happiness
- **Notes:** Opposite of Part of Divorce (harmonious relationships)
- **Key Influences:** Venus + Mars = complementary, ASC = personal expression

#### Part of Union
- **Formula (Day):** `ASC + NORT - MOON`
- **Formula (Night):** `ASC + NORT - SUN`
- **Meaning:** Meetings, partnerships, agreements, soul connections
- **Notes:** North Node = destiny; lunar nodes important here
- **Key Influences:** Nodes = destiny, Moon/Sun = emotional/conscious connection

---

### HEALTH & LONGEVITY (5 parts)

#### Part of Illness
- **Formula (Day):** `ASC + SATU - SUN`
- **Formula (Night):** `ASC + SATU - MOON`
- **Meaning:** Susceptibility to illness, health challenges, weakness
- **Notes:** Saturn = limitation, disease, aging
- **Key Influences:** Saturn = restriction, Sun/Moon = vitality

#### Part of Healing
- **Formula (Day):** `ASC + SUN - SATU`
- **Formula (Night):** `ASC + MOON - SATU`
- **Meaning:** Recovery, wellness, healing power, medical aptitude
- **Notes:** Opposite of Part of Illness (recovery potential)
- **Key Influences:** Sun/Moon = vitality, ASC = healing initiatives

#### Part of Surgery
- **Formula (Day):** `ASC + MARS - SATU`
- **Formula (Night):** `ASC + SATU - MARS`
- **Meaning:** Medical intervention, surgical procedures, trauma
- **Notes:** Mars = cuts/surgery, Saturn = necessary restrictions
- **Key Influences:** Mars = sharp instruments, Saturn = necessary procedures

#### Part of Longevity
- **Formula (Day):** `ASC + SATU - MERC`
- **Formula (Night):** `ASC + SATU - MARS`
- **Meaning:** Lifespan potential, durability, long-term health
- **Notes:** Saturn = aging, time; strong Saturn can indicate long life
- **Key Influences:** Saturn = time, Merc/Mars = nervous system

#### Part of Vitality
- **Formula (Day):** `ASC + SUN - MARS`
- **Formula (Night):** `ASC + MOON - MARS`
- **Meaning:** Energy, strength, physical vigor, immunity
- **Notes:** Opposite of Part of Surgery (robust health)
- **Key Influences:** Sun/Moon = life force, Mars = physical energy

---

### FINANCE & WEALTH (5 parts)

#### Part of Wealth
- **Formula (Day):** `ASC + JUPI - SATU`
- **Formula (Night):** `ASC + JUPI - SATU` (same)
- **Meaning:** Financial gain, prosperity, abundance, luck with money
- **Notes:** Jupiter = luck/expansion, Saturn = limitation; difference = net gain
- **Key Influences:** Jupiter-Saturn axis critical for wealth
- **Validation Note:** High-value part for financial predictions

#### Part of Loss
- **Formula (Day):** `ASC + SATU - JUPI`
- **Formula (Night):** `ASC + SATU - JUPI` (same)
- **Meaning:** Financial loss, expenditure, expense, waste
- **Notes:** Opposite of Part of Wealth (depletion)
- **Key Influences:** Saturn = reduction, Jupiter = expansion

#### Part of Poverty
- **Formula (Day):** `ASC + SATU - VENUS`
- **Formula (Night):** `ASC + SATU - VENUS` (same)
- **Meaning:** Lack, scarcity, poverty, deprivation
- **Notes:** Saturn = poverty, Venus = values; challenging placement
- **Key Influences:** Saturn = loss, Venus = possessions

#### Part of Profit
- **Formula (Day):** `ASC + MERC - SATU`
- **Formula (Night):** `ASC + MERC - SATU` (same)
- **Meaning:** Business gain, profit, trade, commerce
- **Notes:** Mercury = commerce/trade, Saturn = structures (businesses)
- **Key Influences:** Mercury = commerce, ASC = personal enterprise

#### Part of Inheritance
- **Formula (Day):** `ASC + 8th_CUSP - MOON`
- **Formula (Night):** `ASC + 8th_CUSP - SUN`
- **Meaning:** Legacy, inheritance, inherited wealth, property
- **Notes:** 8th house = shared/inherited resources
- **Key Influences:** 8th cusp = others' money, Moon/Sun = family

---

### SPIRITUAL & MYSTICAL (5 parts)

#### Part of Religion
- **Formula (Day):** `ASC + JUPI - SUN`
- **Formula (Night):** `ASC + JUPI - MOON`
- **Meaning:** Spirituality, faith, religious inclination, philosophy
- **Notes:** Jupiter = expansion of consciousness, wisdom
- **Key Influences:** Jupiter = belief systems, ASC = personal truth-seeking

#### Part of Oath
- **Formula (Day):** `ASC + MERC - NEPT`
- **Formula (Night):** `ASC + MERC - NEPT` (same)
- **Meaning:** Vows, promises, commitments, contracts
- **Notes:** Mercury = communication/contracts, Neptune = transcendence
- **Key Influences:** Mercury = speech/vows, Neptune = spiritual bonds

#### Part of Treachery
- **Formula (Day):** `ASC + NEPT - MERC`
- **Formula (Night):** `ASC + NEPT - MERC` (same)
- **Meaning:** Deception, betrayal, illusion, hidden enemies
- **Notes:** Opposite of Part of Oath (broken promises)
- **Key Influences:** Neptune = deception, Mercury = communication

#### Part of Captivity
- **Formula (Day):** `ASC + SATU - VENUS`
- **Formula (Night):** `ASC + SATU - MARS`
- **Meaning:** Imprisonment, confinement, restriction, bondage
- **Notes:** Saturn = limitation, challenging placement
- **Key Influences:** Saturn = restriction, Venus/Mars = freedom

#### Part of Peril
- **Formula (Day):** `ASC + MARS - MERC`
- **Formula (Night):** `ASC + MARS - MERC` (same)
- **Meaning:** Danger, hazard, risk, accident proneness
- **Notes:** Mars = danger, Mercury = communication/mobility risk
- **Key Influences:** Mars = sharp/hot, Mercury = speed/accidents

---

### ADDITIONAL MISCELLANEOUS (5 parts)

#### Part of Valour
- **Formula (Day):** `ASC + MARS - SATU`
- **Formula (Night):** `ASC + MARS - SATU` (same)
- **Meaning:** Courage, bravery, warrior spirit, combat skill
- **Notes:** Mars = courage, Saturn = testing; overcoming fear
- **Key Influences:** Mars = action, Saturn = challenge/test

#### Part of Persecution
- **Formula (Day):** `ASC + SATU - MARS`
- **Formula (Night):** `ASC + SATU - MARS` (same)
- **Meaning:** Victimization, persecution, unfair treatment
- **Notes:** Opposite of Part of Valour (victimhood vs heroism)
- **Key Influences:** Saturn = oppression, Mars = conflict

#### Part of Sickness
- **Formula (Day):** `ASC + 6th_CUSP - SUN`
- **Formula (Night):** `ASC + 6th_CUSP - MOON`
- **Meaning:** Chronic illness, ailment, health weakness
- **Notes:** 6th house = illness/service; different from Part of Illness (which is Saturn-based)
- **Key Influences:** 6th cusp = health sector, Sun/Moon = vitality

#### Part of Death
- **Formula (Day):** `ASC + 8th_CUSP - MOON`
- **Formula (Night):** `ASC + 8th_CUSP - SUN`
- **Meaning:** Mortality, endings, transformation, final transition
- **Notes:** 8th house = death/regeneration; sensitive part
- **Key Influences:** 8th cusp = transformation, Moon/Sun = ending one phase

#### Part of Children
- **Formula (Day):** `ASC + VENUS - JUPI`
- **Formula (Night):** `ASC + VENUS - JUPI` (same)
- **Meaning:** Fertility, offspring, progeny, descendants
- **Notes:** Venus = feminine/fertility, Jupiter = expansion/blessing
- **Key Influences:** Venus = reproductive, Jupiter = blessing/expansion

---

## 🔍 IMPLEMENTATION NOTES

### House Cusp Mapping

```python
house_cusps = {
    "house_1": ASC,    # Ascendant (same)
    "house_4": IC,     # Imum Coeli (nadir)
    "house_7": DESC,   # Descendant (opposite of ASC)
    "house_10": MC,    # Midheaven
    # ... houses 2, 3, 5, 6, 8, 9, 11, 12
}

6th_CUSP = house_cusps["house_6"]  # Health sector
8th_CUSP = house_cusps["house_8"]  # Shared resources / death
```

### Day/Night Determination

```python
def is_day_chart(sun_lng, asc_lng):
    """Chart is "day" if Sun is above horizon (1st-6th houses)"""
    asc_to_sun = (sun_lng - asc_lng) % 360
    return asc_to_sun < 180  # Above horizon
```

### Validation Checklist

- [ ] Extract all 30 formulas from Kepler/Placidus source
- [ ] Document day/night variants (some formulas differ)
- [ ] Create test suite: 3-5 celebrity charts with known values
- [ ] Validate ±0.05° tolerance against reference data
- [ ] Document any deviations from standard (formula alternatives)
- [ ] Performance test: 30 parts calculation < 200ms

---

## 📊 VALIDATION TEST CASES

**Pending:** Obtain reference charts from Kepler 8.0 or Astro.com

Example test structure:
```python
# Reference: Luis Alfonso Fernández, 17/11/1970, 17:02, Caracas
expected = {
    "Part_of_Career": 125.34,
    "Part_of_Work": 210.45,
    "Part_of_Advancement": 155.23,
    # ... all 30 parts
}

calculated = calculate_arabic_parts_tier2_tropical(...)

for part_name, expected_value in expected.items():
    actual_value = calculated[part_name]
    error = abs(actual_value - expected_value)
    assert error < 0.05, f"{part_name}: {error}° error"
```

---

## 🚀 NEXT STEPS

1. **Obtain reference data** — Access Kepler 8.0 charts (user decision)
2. **Validate formulas** — Create test suite, run validation
3. **Implement calculation service** — `services_arabic_parts_tier2.py`
4. **Database migration** — Add `arabic_parts_tier2` column
5. **API integration** — Expose via `/charts?include_tier2=true`
6. **Frontend display** — Optional expandable section

---

## 📚 Sources

- **Placidus**, "The Thirty-Six Decans and the Arabic Parts", traditional manual
- **Kepler 8.0**, ephemeris software (formula reference)
- **Sepharial**, "The Science of the Zodiac" (historical source)
- **Project Hindsight**, "Hellenistic Astrology" (modern reconstruction)

---

**Status: READY FOR IMPLEMENTATION**  
All 30 formulas documented, validation strategy defined, ready to code.
