"""Original, schematic line drawings. These depict the model, never the input scale."""
from calculator_icons import icon


DRAWINGS = {
    "pipe-flow": """
<g transform="rotate(-10 100 46)">
  <path class="solid" d="M43 18a14 28 0 0 0 0 56h109V18Z"/>
  <path class="tint" d="M30 56h120v18H43q-10-1-13-18"/>
  <ellipse class="solid" cx="152" cy="46" rx="14" ry="28"/>
  <ellipse class="tint" cx="152" cy="46" rx="10" ry="23"/>
  <path d="M52 18a14 28 0 0 0 0 56M58 18a14 28 0 0 0 0 56M62 24h71M62 68h71"/>
  <path class="heavy" d="M7 46h27l-6-5m6 5-6 5M60 46h62l-7-6m7 6-7 6M68 35h37l-5-4m5 4-5 4M68 57h37l-5-4m5 4-5 4"/>
  <path class="fine" d="M154 18h32m-32 56h32m-7-56v56m-3-53 6-6m-6 62 6-6"/>
  <text x="184" y="50">D</text>
</g>""",
    "axial-deformation": """
<path class="solid" d="M53 37l14-12h82v30l-14 12H53Z"/>
<path class="tint" d="M53 37h82v30H53Z"/>
<path d="M135 67V37l14-12M53 37h82M65 37l14-12M65 37v30"/>
<path class="fine" d="M54 33V9m95 12V9M49 14h42m18 0h46m-104 3 6-6m89 6 6-6"/>
<text x="97" y="17">L</text>
<path class="dashed" d="M30 46h139M117 37v30m8-30v30"/>
<path class="heavy" d="M59 46H9l8-6m-8 6 8 6m125-6h50l-8-6m8 6-8 6"/>
<text x="24" y="38">F</text><text x="165" y="38">F</text>
<path class="fine" d="M68 72v6m-4-3h8m70-8v9m-4-4h8"/>
""",
    "hydraulic-power": """
<path class="solid" d="M20 41h54v18H20zm90-24h56v17h-56z"/>
<path class="tint" d="M82 69l-8 11h55l-8-11zM101 17a31 31 0 1 0 31 31V34h11V17Z"/>
<circle class="solid" cx="101" cy="48" r="24"/>
<circle class="tint" cx="101" cy="48" r="5"/>
<path d="M101 43q-6-7 5-15m0 20q7-6 15 5m-20 0q6 7-5 15m0-20q-7 6-15-5M26 41v18m34-18v18m96-42v17"/>
<path class="heavy" d="M6 50h40l-6-4m6 4-6 4m101-29h45l-6-4m6 4-6 4"/>
<path class="fine" d="M35 41V29m-8 0a10 10 0 1 1 16 0Z M35 24l5-7m40 67h44"/>
""",
    "buoyancy": """
<path class="solid" d="M48 34h103l-15 29H63Z"/>
<path d="M69 34l6-15h49l7 15M84 19v-7h17v7m-21 8h9m6 0h9m6 0h9"/>
<path class="tint" d="M55 47h89l-8 16H63z"/>
<path d="M13 47q7-5 14 0t14 0 14 0 14 0 14 0 14 0 14 0 14 0 14 0 14 0 14 0 14 0M29 56q7-5 14 0t14 0m84 0q7-5 14 0t14 0"/>
<path class="heavy" d="M77 83V53l-5 6m5-6 5 6m40 24V53l-5 6m5-6 5 6M100 36v22l-5-6m5 6 5-6"/>
<path class="fine" d="M36 65h20m90 1h17m-120 8h9m92-1h9"/>
""",
    "ideal-gas": """
<path class="solid" d="M60 22v45a40 13 0 0 0 80 0V22"/>
<path class="tint" d="M60 22a40 13 0 0 0 80 0v8a40 13 0 0 1-80 0Z"/>
<ellipse class="solid" cx="100" cy="22" rx="40" ry="13"/>
<path class="dashed" d="M60 67a40 13 0 0 1 80 0M54 22H35m19 45H35"/>
<path d="M42 23v44m-3-41 3-4 3 4m-6 37 3 4 3-4"/>
<text x="27" y="49">V</text>
<path class="heavy" d="M86 3v18l-4-5m4 5 4-5m23-13v18l-4-5m4 5 4-5"/>
<g class="dots"><circle cx="72" cy="45" r="3"/><circle cx="96" cy="65" r="3"/>
<circle cx="108" cy="51" r="3"/><circle cx="125" cy="67" r="3"/>
<circle cx="79" cy="60" r="3"/><circle cx="128" cy="44" r="3"/></g>
<path class="fine" d="M72 45l12 4m-5 11-7 6m24-1 5-9m7-5 6 7m11 9 8-7m-5-16-7 8"/>
""",
    "wall-conduction": """
<path class="solid" d="M76 24l26-16 27 8v54l-26 16-27-8Z"/>
<path class="tint" d="M76 24l27 8v54l-27-8Z"/>
<path d="M76 24l27 8 26-16m-26 16v54M89 82V28l26-16"/>
<path class="fine" d="M80 36l6-5m-6 15 6-5m-6 15 6-5m-6 15 6-5m-6 15 6-5"/>
<path class="heavy" d="M23 35h41l-6-5m6 5-6 5M23 52h41l-6-5m6 5-6 5M23 69h41l-6-5m6 5-6 5M137 27h40l-6-5m6 5-6 5m-34 12h40l-6-5m6 5-6 5m-34 12h40l-6-5m6 5-6 5"/>
<text x="31" y="24">T₁</text><text x="148" y="81">T₂</text>
""",
    "shaft-power": """
<g transform="rotate(-9 100 46)">
<path class="solid" d="M31 34a6 12 0 0 0 0 24h144V34z"/>
<ellipse class="tint" cx="175" cy="46" rx="6" ry="12"/>
<path class="tint" d="M71 14a14 32 0 0 0 0 64h18V14Z"/>
<ellipse class="solid" cx="89" cy="46" rx="14" ry="32"/>
<path class="solid" d="M89 24a9 22 0 0 0 0 44h27V24Z"/>
<ellipse class="tint" cx="116" cy="46" rx="9" ry="22"/>
<path class="solid" d="M116 34a5 12 0 0 0 0 24h56a6 12 0 0 1 0-24Z"/>
<path d="M37 39h18m62 14h47M65 18h14m-16 7h15m-19 8h17m-17 9h15m-15 9h15m-14 9h16m-13 8h15"/>
<path class="heavy" d="M150 26c-12-20-25 36-7 46q7 4 10-10l-5 4m5-4 2 7"/>
<text x="128" y="16">τ</text>
</g>""",
    "sensible-heat": """
<path class="solid" d="M49 21h8v46q0 8 8 8h59q8 0 8-8V21h8"/>
<path class="tint" d="M57 44q8-5 16 0t16 0 16 0 16 0 11 0v23q0 8-8 8H65q-8 0-8-8Z"/>
<path d="M57 30h10m-10 8h6m-6 8h10m-10 8h6m-6 8h10m84-37a5 5 0 0 1 10 0v33a10 10 0 1 1-10 0zM168 27h6m-6 9h4m-4 9h6"/>
<path class="heavy" d="M156 42v24M76 34q6-6 0-12t0-12m18 24q6-6 0-12t0-12m18 24q6-6 0-12t0-12"/>
<path d="M65 82h59m-52 4h45"/>
<g class="dots"><circle cx="156" cy="66" r="4"/></g>
""",
    "hydrostatic-pressure": """
<path class="solid" d="M40 12v68h113V12"/>
<path class="tint" d="M41 33h111v46H41Z"/>
<path class="fine" d="M42 33h110m10 0h17m-17 34h17m-8-34v34m-4-30 4-4 4 4m-8 26 4 4 4-4"/>
<text x="181" y="53">h</text><text x="61" y="55">ρ</text>
<circle class="solid" cx="109" cy="67" r="4"/><path class="dashed" d="M113 67h49"/>
<path class="heavy" d="M100 8v20m-5-6 5 6 5-6M109 42v18m-5-6 5 6 5-6"/>
<text x="114" y="18">p</text>
""",
    "thermal-expansion": """
<path class="solid" d="M40 39h95v18H40Z"/><path class="tint" d="M135 39h24v18h-24Z"/>
<path class="dashed" d="M135 29v35"/>
<path class="fine" d="M40 35V16m95 15V16M40 18h95m-91-4-4 4 4 4m87-8 4 4-4 4"/>
<text x="82" y="12">L₀</text><path class="heavy" d="M140 70h19m-4-5 4 5-4 5"/>
<text x="123" y="85">ΔL</text><path class="fine" d="M53 70h57m-52-4h47M31 39v18"/>
<path class="heavy" d="M81 33q-5-5 0-10m14 10q-5-5 0-10m14 10q-5-5 0-10"/>
""",
    "stream-energy-balance": """
<rect class="solid" x="45" y="18" width="109" height="55" rx="7"/>
<path class="tint" d="M45 46h109v20q0 7-7 7H52q-7 0-7-7Z"/>
<path class="heavy" d="M12 33h176m-8-5 8 5-8 5M188 59H12l8-5m-8 5 8 5"/>
<path class="fine" d="M65 39v13m-3-4 3 4 3-4M100 39v13m-3-4 3 4 3-4M135 39v13m-3-4 3 4 3-4"/>
<text x="15" y="22">Tₕ</text><text x="166" y="77">T꜀</text><text x="91" y="16">Q̇</text>
""",
    "spring-energy": """
<path class="solid" d="M19 18h8v56h-8Z"/><path class="fine" d="M19 27l-9 8m9 6-9 8m9 6-9 8"/>
<path class="heavy" d="M27 46h9l7-13 12 26 12-26 12 26 12-26 12 26 12-13h10"/>
<rect class="tint" x="125" y="31" width="27" height="31"/>
<path class="dashed" d="M105 12v20m0 30v20M139 64v18"/>
<path class="fine" d="M105 76h34m-30-4-4 4 4 4m26-8 4 4-4 4"/>
<text x="119" y="89">x</text><path class="heavy" d="M123 20H89l6-5m-6 5 6 5"/>
<text x="103" y="10">F</text>
""",
}


def drawing(slug):
    if slug not in DRAWINGS:
        return icon(slug)
    return (f'<svg class="diagram" aria-hidden="true" viewBox="0 0 200 92" '
            f'fill="none" stroke="currentColor" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round">{DRAWINGS[slug]}</svg>')
