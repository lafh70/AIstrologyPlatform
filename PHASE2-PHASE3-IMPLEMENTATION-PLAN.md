# PHASE 2 & PHASE 3: Implementation Plan

**Timeline:** 8 weeks (56 calendar days)  
**Start Date:** 2026-07-20  
**Target Completion:** 2026-09-15  
**Status:** PENDING APPROVAL

---

## Executive Summary

Build professional chart visualization (Phase 2) + Arabic Parts expansion (Phase 3):

| Phase | Deliverable | Timeline | Status |
|-------|-------------|----------|--------|
| **Phase 2.1** | Backend SVG + Frontend component | Weeks 1-2 | → READY |
| **Phase 2.2** | PNG export + AI interpretations | Weeks 3-4 | → READY |
| **Phase 3.1** | Tier 2 formula extraction + validation | Weeks 1-2 (parallel) | → READY |
| **Phase 3.2** | Tier 2 calculation service | Weeks 3-4 (parallel) | → READY |
| **Integration** | All systems working together | Week 5 | → READY |
| **Testing & QA** | E2E validation, performance tuning | Weeks 6-8 | → READY |

---

## PHASE 2: Chart Visualization (Kepler-Style)

### 2.1: Backend SVG Generation (Week 1)

**Goal:** Create `/api/v1/charts/{id}/svg` endpoint that returns professional Kepler-style SVG

**Work Items:**

1. **Create SVG generator service** (`backend/services_svg_renderer.py`)
   - Input: Chart data (planets, houses, aspects, arabic_parts)
   - Output: Scalable SVG (D3 or custom math)
   - Features:
     - Zodiac wheel (360° ring with sign labels)
     - Planet glyphs positioned by longitude
     - House cusps (1-12) marked on inner ring
     - Ascendant (ASC) and Midheaven (MC) labeled
     - Arabic Parts symbols (✦, ✥, etc.)
     - Aspect lines (color-coded: red/square, green/trine, etc.)
     - Degree markers every 10°

2. **API Endpoint** (`backend/api_v1_charts.py`)
   ```python
   @router.get("/{chart_id}/svg")
   async def get_chart_svg(chart_id: int, db: Session = Depends(get_db)):
       """Returns raw SVG XML (application/svg+xml)"""
       chart = db.query(Chart).filter(Chart.id == chart_id).first()
       if not chart:
           raise HTTPException(404)
       svg = svg_renderer.render(chart)
       return Response(content=svg, media_type="image/svg+xml")
   ```

3. **Reference Validation**
   - Render Luis Alfonso's chart (17/11/1970, 17:02, Caracas)
   - Compare visually against Astro.com / Kepler output
   - Tolerance: Planet positions ±1° (visual rendering tolerance)

**Estimated Effort:** 2-3 days

---

### 2.2: Frontend SVG Component (Week 1)

**Goal:** React component to display Kepler wheel in Next.js dashboard

**Work Items:**

1. **Component** (`frontend/components/ChartWheel.tsx`)
   ```typescript
   export interface ChartWheelProps {
     chartId: number;
     size?: "sm" | "md" | "lg";  // Default: md (500px)
     showAspectLines?: boolean;   // Default: true
     showArabicParts?: boolean;   // Default: true (Tier 1 only)
   }
   
   export function ChartWheel({ chartId, ...props }: ChartWheelProps) {
     // 1. Fetch chart data from API
     // 2. Render SVG (via backend endpoint or client-side)
     // 3. Responsive container
   }
   ```

2. **Integration**
   - Fetch from `/api/v1/charts/{id}` (chart data)
   - Fetch from `/api/v1/charts/{id}/svg` (SVG rendering)
   - Display in dashboard page (`app/dashboard/chart/[id]/page.tsx`)

3. **Styling**
   - Tailwind: responsive container + dark mode support
   - SVG styling: CSS variables for colors (aspect colors, zodiac ring, etc.)

**Estimated Effort:** 1-2 days

---

### 2.3: SVG Export (Week 2)

**Goal:** Download chart as SVG file

**Work Items:**

1. **Frontend export component** (`frontend/components/ExportChart.tsx`)
   ```typescript
   export function ExportChart({ chartId }: { chartId: number }) {
     const handleExportSVG = async () => {
       const svg = await fetch(`/api/v1/charts/${chartId}/svg`);
       const blob = await svg.blob();
       const url = URL.createObjectURL(blob);
       const a = document.createElement('a');
       a.href = url;
       a.download = `chart-${chartId}.svg`;
       a.click();
     };
     
     return <button onClick={handleExportSVG}>Download SVG</button>;
   }
   ```

2. **Button placement**
   - Add to chart detail page (next to chart title)
   - Icon: download arrow

**Estimated Effort:** 0.5 days

---

### 2.4: PNG Export (Week 2)

**Goal:** Download chart as PNG image (shareable, embeddable)

**Work Items:**

1. **Backend PNG endpoint** (`backend/services_png_renderer.py`)
   - Use: `PIL/Pillow` or `CairoSVG` to convert SVG → PNG
   - Inputs: SVG data, DPI (default 150)
   - Output: PNG binary
   
   OR
   
   **Frontend PNG export** (client-side, via `html2canvas`)
   ```typescript
   import html2canvas from 'html2canvas';
   
   const handleExportPNG = async () => {
     const svgElement = document.querySelector('#chart-svg');
     const canvas = await html2canvas(svgElement);
     const link = document.createElement('a');
     link.href = canvas.toDataURL('image/png');
     link.download = `chart-${chartId}.png`;
     link.click();
   };
   ```

2. **Decision:** Client-side (html2canvas) is simpler, avoids server overhead
   - Add dependency: `npm install html2canvas`
   - Export button: "Download PNG"

**Estimated Effort:** 1 day

---

### 2.5: AI Interpretations Display (Week 2)

**Goal:** Show AI analysis below chart

**Work Items:**

1. **Fetch interpretations** (API already exists from Phase 1)
   ```
   GET /api/v1/charts/{id}/interpretations
   {
     "data": [
       {
         "id": 1,
         "content": "Your Sun in Scorpio indicates...",
         "ai_provider": "openai",
         "created_at": "2026-07-19T..."
       }
     ]
   }
   ```

2. **Display component** (`frontend/components/ChartInterpretations.tsx`)
   ```typescript
   export function ChartInterpretations({ chartId }: { chartId: number }) {
     const { data: interpretations } = useFetch(
       `/api/v1/charts/${chartId}/interpretations`
     );
     
     return (
       <div className="mt-8 space-y-4">
         {interpretations?.data.map(interp => (
           <div key={interp.id} className="p-4 bg-slate-50 dark:bg-slate-900 rounded">
             <p className="text-sm text-gray-600">{interp.content}</p>
             <p className="text-xs mt-2 text-gray-400">
               via {interp.ai_provider} • {new Date(interp.created_at).toLocaleDateString()}
             </p>
           </div>
         ))}
       </div>
     );
   }
   ```

3. **Page layout**
   ```
   ┌─────────────────────────┐
   │ Chart Title + Buttons   │
   ├─────────────────────────┤
   │                         │
   │    KEPLER WHEEL SVG     │
   │    (500px × 500px)      │
   │                         │
   ├─────────────────────────┤
   │ AI INTERPRETATIONS      │
   │ "Your Sun in Scorpio..." │
   │ "Moon in Pisces shows..." │
   └─────────────────────────┘
   ```

**Estimated Effort:** 1 day

---

## PHASE 3: Tier 2 Arabic Parts Expansion

### 3.1: Formula Extraction & Validation (Weeks 1-2, parallel with Phase 2.1-2.2)

**Goal:** Document all 30 Tier 2 formulas with validation

**Work Items:**

1. **Research** (1-2 days)
   - Extract formulas from:
     - Kepler 8.0 tables (if accessible via source)
     - Placidus manual
     - Sepharial's "The Science of the Zodiac"
     - Astro.com reference data (if available)
   - Validate against professional astrology databases
   - Document day/night chart differences

2. **Create formula reference** (`docs/adr/TIER2_FORMULAS.md`)
   ```markdown
   # Tier 2 Arabic Parts Formulas
   
   ## Career Parts
   
   ### Part of Career
   - Formula: ASC + MC - SUN
   - Day/Night: Same formula (Placidus standard)
   - Meaning: Professional path, ambition, career direction
   - Notes: Sensitive to MC calculation (house system dependent)
   
   ### Part of Work
   - Formula: ASC + MERCURY - SUN (day), ASC + MERCURY - MOON (night)
   - Day/Night: Different
   - Meaning: Daily work, employment, colleagues
   
   ... (28 more parts)
   ```

3. **Test case creation** (1 day)
   - Collect reference data: 3-5 celebrity charts with known Tier 2 positions
   - Expected values documented
   - Validation tolerance: ±0.05°

**Estimated Effort:** 2-3 days

---

### 3.2: Tier 2 Calculation Service (Weeks 2-3)

**Goal:** Implement `calculate_arabic_parts_tier2_*()` functions

**Work Items:**

1. **New service file** (`backend/services_arabic_parts_tier2.py`)
   ```python
   @dataclass
   class ArabicPartsTier2Result:
       Part_of_Career: float
       Part_of_Work: float
       Part_of_Advancement: float
       Part_of_Marriage: float
       Part_of_Love: float
       # ... 25 more parts
       Chiron: Optional[float]
       
       def to_dict(self) -> dict[str, Optional[float]]:
           return dataclasses.asdict(self)
   
   def calculate_arabic_parts_tier2_tropical(
       sun_longitude: float,
       moon_longitude: float,
       mercury_longitude: float,
       # ... all planets + ascendant + midheaven
       # ... house cusps 1-12
       julian_date: float
   ) -> ArabicPartsTier2Result:
       """Calculate all 30 Tier 2 parts (tropical)"""
       # Implementation
       return ArabicPartsTier2Result(...)
   
   def calculate_arabic_parts_tier2_sidereal(
       # ... same signature + ayanamsa parameter
   ) -> ArabicPartsTier2Result:
       """Calculate all 30 Tier 2 parts (sidereal, Lahiri)"""
       return ArabicPartsTier2Result(...)
   ```

2. **Integration into ephemeris service** (`backend/services_ephemeris.py`)
   ```python
   def _calc_arabic_parts_tier2(
       self, jd: float, planets, houses, zodiac_system, ayanamsa
   ) -> tuple[Optional[dict], Optional[float]]:
       """Calculates Tier 2 parts (optional, on demand)"""
       if zodiac_system == "tropical":
           result = calculate_arabic_parts_tier2_tropical(...)
       else:
           result = calculate_arabic_parts_tier2_sidereal(..., ayanamsa)
       return result.to_dict(), ayanamsa_value
   ```

3. **Validation** (1-2 days)
   - Run against reference test cases
   - Tolerance check: ±0.05° for all 30 parts
   - Document any deviations

**Estimated Effort:** 3-4 days

---

### 3.3: Database Migration & API (Week 3-4)

**Goal:** Persist Tier 2 data and expose via API

**Work Items:**

1. **Alembic migration** (`backend/alembic/versions/002_add_tier2_arabic_parts.py`)
   ```python
   def upgrade() -> None:
       op.add_column('charts', sa.Column('arabic_parts_tier2', sa.JSON(), nullable=True))
       op.add_column('charts', sa.Column('tier2_version', sa.String(), nullable=True))
   
   def downgrade() -> None:
       op.drop_column('charts', 'arabic_parts_tier2')
       op.drop_column('charts', 'tier2_version')
   ```

2. **Model update** (`backend/models.py`)
   ```python
   class Chart(Base):
       # ... existing fields
       arabic_parts: Mapped[Optional[dict[str, Any]]]  # Tier 1
       arabic_parts_tier2: Mapped[Optional[dict[str, Any]]]  # Tier 2
       tier2_version: Mapped[Optional[str]]  # e.g., "placidus_30_2026"
   ```

3. **Schema update** (`backend/schemas.py`)
   ```python
   class Chart(ChartBase):
       # ... existing fields
       arabic_parts: Optional[dict[str, Optional[float]]] = None
       arabic_parts_tier2: Optional[dict[str, Optional[float]]] = None
       tier2_version: Optional[str] = None
   ```

4. **API endpoint update** (`backend/api_v1_charts.py`)
   ```python
   @router.post("/", response_model=ChartSchema)
   async def create_chart(
       chart: ChartCreate,
       include_tier2: bool = False,  # Query param
       user_id: int,
       db: Session = Depends(get_db)
   ):
       # Calculate Tier 1 (always)
       tier1_parts = ephemeris_service._calc_arabic_parts(...)
       
       # Calculate Tier 2 (optional, performance trade-off)
       tier2_parts = None
       if include_tier2:
           tier2_parts = ephemeris_service._calc_arabic_parts_tier2(...)
       
       new_chart = Chart(
           # ... existing fields
           arabic_parts=tier1_parts,
           arabic_parts_tier2=tier2_parts,
           tier2_version="placidus_30_2026" if include_tier2 else None,
       )
       db.add(new_chart)
       db.commit()
       return new_chart
   ```

**Estimated Effort:** 1-2 days

---

### 3.4: Frontend Display (Week 4, optional)

**Goal:** Optional expandable section showing Tier 2 parts

**Work Items:**

1. **Component** (`frontend/components/ArabicPartsTier2Details.tsx`)
   ```typescript
   export function ArabicPartsTier2Details({ chart }: { chart: Chart }) {
     const [expanded, setExpanded] = useState(false);
     
     if (!chart.arabic_parts_tier2) {
       return <p className="text-sm text-gray-400">Tier 2 parts not calculated</p>;
     }
     
     return (
       <div className="mt-6">
         <button onClick={() => setExpanded(!expanded)} className="text-sm font-bold">
           {expanded ? '▼' : '▶'} Advanced Arabic Parts (30 parts)
         </button>
         {expanded && (
           <div className="grid grid-cols-2 gap-2 mt-4 text-sm">
             {Object.entries(chart.arabic_parts_tier2).map(([name, value]) => (
               <div key={name} className="flex justify-between p-2 bg-slate-50">
                 <span>{name}:</span>
                 <span className="font-mono">{value?.toFixed(2)}°</span>
               </div>
             ))}
           </div>
         )}
       </div>
     );
   }
   ```

2. **Integration**
   - Add to chart detail page (below Tier 1 parts and interpretations)
   - Collapsed by default (performance, UX)

**Estimated Effort:** 0.5-1 day (optional)

---

## Integration & Testing (Weeks 5-8)

### Week 5: Full Integration
- All Phase 2 components working
- All Phase 3 calculations working
- Database migrations applied
- API endpoints returning combined data

### Weeks 6-7: QA & Validation
- End-to-end test: Create chart → See wheel → See Tier 1 + Tier 2 → Export PNG/SVG
- Reference validation: 5 test charts against Kepler/Astro.com
- Performance profiling: Tier 1 + Tier 2 calculation time
- Browser compatibility: Chrome, Safari, Firefox, mobile

### Week 8: Optimization & Documentation
- SVG rendering performance tuning
- Frontend bundle size optimization
- API response time optimization (Tier 2 caching?)
- Write deployment guide

---

## Success Criteria

| Criterion | Definition | Pass/Fail |
|-----------|-----------|-----------|
| Visual Fidelity | Kepler wheel matches Astro.com ±1° | |
| Accuracy (Tier 1) | Arabic Parts ±0.05° vs reference | |
| Accuracy (Tier 2) | All 30 parts ±0.05° vs reference | |
| Export Quality | PNG/SVG downloads without errors | |
| Performance | Chart creation < 2s (Tier 1 + Tier 2) | |
| AI Integration | Interpretations display correctly | |
| Mobile Responsiveness | Chart readable on phones/tablets | |
| Test Coverage | >85% unit tests + integration tests | |

---

## Resource Allocation

**Team Composition:**
- 1 Backend engineer (Arabic Parts Tier 2, SVG generation, API)
- 1 Frontend engineer (React components, export, UI)
- 1 QA engineer (validation, reference testing)
- Luis Alfonso (Sponsor, decision-making, astrology review)

**Contingency:**
- SVG rendering complexity: +1 week buffer
- Kepler formula discrepancies: +2 days research + validation
- Mobile export issues: +3 days

---

## Next Steps

**Immediate (this week):**
1. ✅ Approve Phase 2 & Phase 3 architecture (ADR-017, ADR-018)
2. → Begin Phase 2.1 (Backend SVG service)
3. → Begin Phase 3.1 (Formula research & extraction)

**By end of Week 1:**
- SVG generator working
- Frontend component rendering
- Tier 2 formulas documented & validated

**By end of Week 2:**
- PNG/SVG export functional
- AI interpretations displaying
- Tier 2 calculations passing validation tests

**Decision Required:**
Should Phase 3.4 (Frontend Tier 2 display) be included in this sprint, or moved to Phase 4?
