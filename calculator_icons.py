"""Small line icons. New catalogue entries can use the default calculator glyph."""

PATHS = {
    "star": "M12 2 15.1 8.5 22 9.5 17 14.4 18.2 21 12 17.8 5.8 21 7 14.4 2 9.5 8.9 8.5Z",
    "list": "M3 5h.5m4 0H21M3 12h.5m4 0H21M3 19h.5m4 0H21",
    "logo": "M12 2 22 7.5v9L12 22 2 16.5v-9Z M2 7.5l10 5.6 10-5.6M12 13v9 M7 10.3l10-5.5 M7 10.3v5",
    "help": "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0 M9 9a3 3 0 1 1 4.5 2.6Q12 12.3 12 14 M12 17h.1",
    "info": "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0 M12 11v6M12 7h.1",
    "grid": "M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z",
    "search": "M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0 M15 15l6 6",
    "arrow": "M9 6l6 6-6 6",
    "down": "M6 9l6 6 6-6",
    "back": "M21 12H3l7-7M3 12l7 7",
    "forward": "M3 12h18l-7-7M21 12l-7 7",
    "reset": "M3 4v6h6M3 10a9 9 0 1 1 1 7",
    "chart": "M4 4v16h17M9 16v-4M14 16V5M19 16V9",
    "filter": "M3 7h5m4 0h9M3 17h11m4 0h3M8 5h4v4H8zM14 15h4v4h-4z",
    "Energy and machinery": "M14 2 4 14h7l-1 8 10-12h-7Z",
    "Fluid mechanics": "M12 2C9 7 5 10 5 14a7 7 0 0 0 14 0c0-4-4-7-7-12ZM8.5 14q0 3 3 3.5",
    "Marine engineering": "M2 6q2.5-3 5 0t5 0 5 0 5 0M2 12q2.5-3 5 0t5 0 5 0 5 0M2 18q2.5-3 5 0t5 0 5 0 5 0",
    "Mechanics of materials": "M4 3h16v4h-6v10h6v4H4v-4h6V7H4z",
    "Thermal engineering": "M9 13V5a3 3 0 0 1 6 0v8a5 5 0 1 1-6 0ZM12 10v7m6-12h3m-3 4h2",
    "pipe-flow": "M2 5h3v14H2zM19 5h3v14h-3zM5 7h14M5 17h14M8 12h8l-2.5-2.5M16 12l-2.5 2.5",
    "axial-deformation": "M8 7h8v10H8zM1 12h7m-4-3-3 3 3 3m12-3h7m-3-3 3 3-3 3",
    "hydraulic-power": "M19 12a7 7 0 1 1-14 0 7 7 0 1 1 14 0M2 12h3m14 0h3M11 9l5 3-5 3zM9 19l-2 2h10l-2-2",
    "buoyancy": "M2 16q2.5-3 5 0t5 0 5 0 5 0M5 12l-1-3h16l-1 3M12 9V2m-3 3 3-3 3 3M5 20h14",
    "ideal-gas": "M5 3h14M7 3v3L4 19q0 2 2 2h12q2 0 2-2L17 6V3M10 10h.2m4 3h.2m-5 4h.2m6 1h.2",
    "wall-conduction": "M9 3h6v18H9zM2 7h4l-2-2m2 2-2 2M2 16h4l-2-2m2 2-2 2M18 7h4l-2-2m2 2-2 2M18 16h4l-2-2m2 2-2 2",
    "shaft-power": "M7 8H2v8h5m10 0h5V8h-5M12 3a5 9 0 1 1-4 3L7 3m1 3 3-1",
    "sensible-heat": "M5 17q-3-3 0-6t0-6m7 12q-3-3 0-6t0-6m7 12q-3-3 0-6t0-6M3 21h18",
    "hydrostatic-pressure": "M4 3v18h16V3M4 9h16M15 10v8m-3-3 3 3 3-3M8 15h.1",
    "thermal-expansion": "M3 9h12v6H3zM15 9h5v6h-5M16 4v3m0 10v3M17 19h5l-2-2m2 2-2 2",
    "stream-energy-balance": "M2 6h20l-4-3m4 3-4 3M22 18H2l4-3m-4 3 4 3M8 9v6m4-6v6m4-6v6",
    "spring-energy": "M2 4v16m0-8h3l2-5 3 10 3-10 3 10 2-5h4M19 7h3v10h-3",
}
DEFAULT = "M5 2h14v20H5zM8 6h8v3H8zM9 13h.1m3 0h.1m3 0h.1M9 17h.1m3 0h.1m3 0h.1"


def icon(name):
    return (f'<svg aria-hidden="true" viewBox="0 0 24 24" width="20" height="20" '
            f'fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" '
            f'stroke-linecap="round"><path d="{PATHS.get(name, DEFAULT)}"/></svg>')
