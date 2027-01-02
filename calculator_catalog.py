"""Shared catalogue and input adapter for all calculator interfaces.

Each calculator declares fields, a sample, formula, assumptions and a callable.
Numerical work stays in the original pure Python modules.
"""
import re
import unicodedata
from dataclasses import dataclass
from functools import lru_cache
from typing import Callable, Mapping
from math import isfinite

from axial_deformation import axial_response
from buoyancy import displaced_mass_kg, buoyant_force_n, net_vertical_force_n
from hydraulic_power import hydraulic_power_kw, shaft_input_kw
from ideal_gas import volume_m3, density_kg_m3
from pipe_flow import mean_velocity_m_s, reynolds_number, flow_regime
from sensible_heat import sensible_heat_j, joules_to_kwh, average_heat_rate_w
from shaft_power import angular_speed_rad_s, shaft_power_w
from wall_conduction import resistance_k_w, conduction_w
from spring_energy import linear_spring
from stream_energy_balance import stream_energy_balance
from thermal_expansion import linear_expansion
from hydrostatic_pressure import hydrostatic_pressures


@dataclass(frozen=True)
class Field:
    key: str
    label: str
    unit: str
    example: float


@dataclass(frozen=True)
class Result:
    label: str
    value: float | str
    unit: str = ""


@dataclass(frozen=True)
class Calculator:
    slug: str
    title: str
    category: str
    summary: str
    formula: str
    assumptions: str
    fields: tuple[Field, ...]
    evaluate: Callable[..., list[Result]]
    topic: str = ""
    aliases: tuple[str, ...] = ()

    def example(self) -> dict[str, str]:
        return {field.key: str(field.example) for field in self.fields}

    def calculate(self, inputs: Mapping[str, str]) -> list[Result]:
        expected = {field.key for field in self.fields}
        if set(inputs) != expected:
            raise ValueError("Provide exactly the listed inputs.")
        values = []
        for field in self.fields:
            try:
                value = float(inputs[field.key])
            except (TypeError, ValueError, OverflowError) as exc:
                raise ValueError(f"{field.label}: enter a number.") from exc
            if not isfinite(value):
                raise ValueError(f"{field.label}: enter a finite number.")
            values.append(value)
        try:
            return self.evaluate(*values)
        except OverflowError as exc:
            raise ValueError("The result is outside the supported numerical range.") from exc


def hydraulic(p, q, eta):
    power = hydraulic_power_kw(p, q)
    return [Result("Ideal fluid power", power, "kW"),
            Result("Estimated shaft input", shaft_input_kw(power, eta), "kW")]


def pipe(q, d, rho, mu):
    v = mean_velocity_m_s(q, d)
    re = reynolds_number(rho, v, d, mu)
    return [Result("Mean velocity", v, "m/s"), Result("Reynolds number", re),
            Result("Approximate regime", flow_regime(re))]


def heat(m, cp, dt, duration):
    q = sensible_heat_j(m, cp, dt)
    return [Result("Sensible heat", q, "J"), Result("Energy", joules_to_kwh(q), "kWh"),
            Result("Average heat rate", average_heat_rate_w(q, duration), "W")]


def buoyancy(rho, volume, mass):
    return [Result("Displaced mass", displaced_mass_kg(rho, volume), "kg"),
            Result("Buoyant force", buoyant_force_n(rho, volume), "N"),
            Result("Net vertical force", net_vertical_force_n(rho, volume, mass), "N")]


def axial(force, area, modulus, length):
    stress, strain, extension = axial_response(force, area, modulus, length)
    return [Result("Nominal stress", stress / 1e6, "MPa"), Result("Strain", strain),
            Result("Length change", extension, "m")]


def gas(amount, temperature, pressure, molar_mass):
    return [Result("Volume", volume_m3(amount, temperature, pressure), "m³"),
            Result("Density", density_kg_m3(pressure, temperature, molar_mass), "kg/m³")]


def wall(thickness, area, conductivity, dt):
    return [Result("Thermal resistance", resistance_k_w(thickness, area, conductivity), "K/W"),
            Result("Heat rate", conduction_w(thickness, area, conductivity, dt), "W")]


def shaft(torque, rpm):
    return [Result("Angular speed", angular_speed_rad_s(rpm), "rad/s"),
            Result("Shaft power", shaft_power_w(torque, rpm), "W")]


def hydrostatic(rho, depth, surface):
    gauge, absolute = hydrostatic_pressures(rho, depth, surface)
    return [Result("Pressure above surface", gauge / 1000, "kPa"),
            Result("Absolute pressure", absolute / 1000, "kPa")]


def expansion(length, coefficient, delta_t):
    change, final = linear_expansion(length, coefficient, delta_t)
    return [Result("Length change", change, "m"), Result("Final length", final, "m")]


def stream(hot_flow, hot_cp, hot_in, hot_out, cold_flow, cold_cp, cold_in):
    power, cold_out = stream_energy_balance(hot_flow, hot_cp, hot_in, hot_out,
                                            cold_flow, cold_cp, cold_in)
    return [Result("Thermal power transferred", power, "W"),
            Result("Cold outlet temperature", cold_out, "K")]


def spring(stiffness, displacement):
    force, energy = linear_spring(stiffness, displacement)
    return [Result("Restoring force", force, "N"), Result("Stored energy", energy, "J")]


CATALOG = (
    Calculator("hydraulic-power", "Hydraulic power", "Fluid mechanics",
               "Estimate ideal fluid power and shaft input.",
               "P = Δp × Q; Pshaft = P / η",
               "Steady flow and assumed overall efficiency. Not pump selection or operating-limit analysis.",
               (Field("pressure", "Pressure difference", "bar", 10),
                Field("flow", "Volumetric flow rate", "L/min", 60),
                Field("efficiency", "Overall efficiency (0 < η ≤ 1)", "fraction", 0.8)), hydraulic,
               topic="Pumps",
               aliases=("pump", "hydraulics", "pumping", "pressure drop")),
    Calculator("pipe-flow", "Circular pipe flow", "Fluid mechanics",
               "Find average velocity, Reynolds number and flow regime.",
               "v = Q / A; Re = ρvD / μ",
               "Steady incompressible circular flow; regime boundaries are approximate. No pipe sizing or pressure-loss assessment.",
               (Field("flow", "Volumetric flow rate", "m³/s", 0.001),
                Field("diameter", "Inner diameter", "m", 0.05),
                Field("density", "Fluid density", "kg/m³", 1000),
                Field("viscosity", "Dynamic viscosity", "Pa·s", 0.001)), pipe,
               topic="Internal flow",
               aliases=("Reynolds number", "Re", "laminar", "turbulent", "transitional", "pipe velocity")),
    Calculator("sensible-heat", "Sensible heat", "Thermal engineering",
               "Estimate heating or cooling energy and average heat rate.",
               "Q = mcₚΔT; heat rate = Q / t",
               "Constant specific heat; no phase change or heat loss. Not electrical heater sizing.",
               (Field("mass", "Mass", "kg", 10),
                Field("cp", "Specific heat", "J/(kg·K)", 4180),
                Field("delta_t", "Signed temperature change", "K", 20),
                Field("duration", "Duration", "s", 836)), heat,
               topic="Heat transfer",
               aliases=("heating", "cooling", "heat capacity", "thermal energy")),
    Calculator("buoyancy", "Hydrostatic buoyancy", "Marine engineering",
               "Calculate displaced mass, buoyant force and net vertical force.",
               "F = ρgV; Fnet = F − mg",
               "Static fluid and known displacement; standard gravity. Not vessel stability, safe loading or seaworthiness.",
               (Field("density", "Fluid density", "kg/m³", 1000),
                Field("volume", "Displaced volume", "m³", 0.1),
                Field("mass", "Object mass (0 for buoyancy alone)", "kg", 100)), buoyancy,
               topic="Hydrostatics",
               aliases=("archimedes", "upthrust", "flotation", "displacement", "buoyant force")),
    Calculator("axial-deformation", "Elastic axial deformation", "Mechanics of materials",
               "Evaluate nominal stress, strain and elongation of an ideal bar.",
               "σ = F / A; ε = σ / E; ΔL = εL",
               "Uniform bar and small linear-elastic deformation; excludes buckling, failure and stress concentrations. Not a structural safety check.",
               (Field("force", "Signed axial force", "N", 1000),
                Field("area", "Cross-sectional area", "m²", 0.0001),
                Field("modulus", "Elastic modulus", "Pa", 200000000000),
                Field("length", "Original length", "m", 1)), axial,
               topic="Axial loading",
               aliases=("stress", "strain", "tension", "compression", "extension", "young's modulus", "hooke")),
    Calculator("ideal-gas", "Ideal gas state", "Thermal engineering",
               "Estimate gas volume and density.",
               "V = nRT / p; ρ = pM / (RT)",
               "Ideal gas, absolute temperature and pressure. Not phase change, high-pressure real gas or pressure vessel sizing.",
               (Field("amount", "Amount of substance", "mol", 1),
                Field("temperature", "Absolute temperature", "K", 300),
                Field("pressure", "Absolute pressure", "Pa", 100000),
                Field("molar_mass", "Molar mass", "kg/mol", 0.02897)), gas,
               topic="Thermodynamics",
               aliases=("ideal gas law", "gas density", "PV=nRT")),
    Calculator("wall-conduction", "Plane-wall conduction", "Thermal engineering",
               "Calculate thermal resistance and signed heat flow.",
               "R = L / (kA); heat rate = ΔT / R",
               "Steady one-dimensional conduction, constant conductivity and fixed surface temperatures. No convection, radiation or thermal safety certification.",
               (Field("thickness", "Thickness", "m", 0.1),
                Field("area", "Wall area", "m²", 2),
                Field("conductivity", "Conductivity", "W/(m·K)", 0.5),
                Field("delta_t", "Signed face temperature difference", "K", 20)), wall,
               topic="Heat transfer",
               aliases=("heat transfer", "conduction", "insulation", "thermal resistance", "fourier")),
    Calculator("shaft-power", "Rotational shaft power", "Energy and machinery",
               "Convert rotational speed and calculate mechanical power.",
               "ω = 2πN / 60; P = τω",
               "Specified torque and speed; excludes losses, acceleration, shaft strength and equipment selection.",
               (Field("torque", "Signed torque", "N·m", 10),
                Field("rpm", "Signed rotational speed", "rpm", 600)), shaft,
               topic="Rotating machinery",
               aliases=("torque", "rpm", "motor", "mechanical power", "angular velocity")),
    Calculator("hydrostatic-pressure", "Hydrostatic pressure", "Marine engineering",
               "Estimate pressure increase with liquid depth and absolute pressure.",
               "Δp = ρgh; p = psurface + Δp",
               "Stationary constant-density liquid and standard gravity; specified absolute surface pressure. Does not assess pressure limits or equipment safety.",
               (Field("density", "Liquid density", "kg/m³", 1000),
                Field("depth", "Depth below surface", "m", 2),
                Field("surface_pressure", "Surface absolute pressure", "Pa", 101325)), hydrostatic,
               topic="Hydrostatics",
               aliases=("liquid column", "water head", "gauge pressure", "static pressure")),
    Calculator("thermal-expansion", "Free linear thermal expansion", "Mechanics of materials",
               "Estimate signed length change and final length with temperature.",
               "ΔL = αL₀ΔT; L = L₀ + ΔL",
               "Unconstrained uniform material, constant linear expansion coefficient and small thermal strain; no restraint forces or safety clearance calculation.",
               (Field("length", "Original length", "m", 2),
                Field("coefficient", "Linear expansion coefficient", "1/K", 0.000012),
                Field("delta_t", "Signed temperature change", "K", 50)), expansion,
               topic="Thermal deformation",
               aliases=("expansion coefficient", "thermal strain", "temperature expansion", "linear expansion")),
    Calculator("stream-energy-balance", "Fluid stream energy balance", "Thermal engineering",
               "Use known hot-side temperatures to infer energy transfer and cold outlet temperature.",
               "Q̇ = ṁh cₚ,h (Th,in − Th,out); Tc,out = Tc,in + Q̇ / (ṁc cₚ,c)",
               "Steady sensible transfer between two streams with constant specific heats and no heat loss. Passive temperature bounds are necessary, not sufficient for a real exchanger. No sizing, phase change or operating limits.",
               (Field("hot_flow", "Hot mass flow rate", "kg/s", 1),
                Field("hot_cp", "Hot specific heat", "J/(kg·K)", 4000),
                Field("hot_in", "Hot inlet temperature", "K", 350),
                Field("hot_out", "Hot outlet temperature", "K", 330),
                Field("cold_flow", "Cold mass flow rate", "kg/s", 2),
                Field("cold_cp", "Cold specific heat", "J/(kg·K)", 4000),
                Field("cold_in", "Cold inlet temperature", "K", 290)), stream,
               topic="Energy balances",
               aliases=("heat exchanger", "counterflow", "thermal power", "mass flow", "first law")),
    Calculator("spring-energy", "Linear spring force and energy", "Mechanics of materials",
               "Calculate ideal restoring force and stored elastic energy.",
               "F = −kx; U = ½kx²",
               "Ideal conservative spring, constant positive stiffness and displacement measured from equilibrium. Excludes dynamic response, damping, coil geometry and load ratings.",
               (Field("stiffness", "Spring stiffness", "N/m", 200),
                Field("displacement", "Signed displacement", "m", 0.1)), spring,
               topic="Elasticity",
               aliases=("spring constant", "elastic potential energy", "hooke law", "restoring force")),
)
BY_SLUG = {c.slug: c for c in CATALOG}
CATEGORIES = tuple(sorted({c.category for c in CATALOG}))


def _terms(text: str) -> list[str]:
    # Match pipe-flow, pipe_flow and pipe flow, as well as m³ and m3.
    return re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", text).casefold())


@lru_cache(maxsize=None)
def _index(c: Calculator) -> dict[str, int]:
    """Keep the strongest signal for each word. Never index exclusions in caveats."""
    weights = {}
    for weight, text in (
        (6, c.title), (5, " ".join(c.aliases)), (4, c.topic),
        (3, c.summary), (2, " ".join(f"{f.label} {f.unit}" for f in c.fields)),
        (1, c.category), (1, c.formula),
    ):
        for term in _terms(text):
            weights.setdefault(term, weight)
    return weights


def find_calculators(query: str = "", category: str = "") -> list[Calculator]:
    """Require every query term and prefer exact words, then prefixes."""
    words = set(_terms(query))
    if query.strip() and not words:
        return []
    ranked = []
    for c in CATALOG:
        if category and c.category != category:
            continue
        index = _index(c)
        score = 0
        for word in words:
            if word in index:
                score += 10 + index[word]
            else:
                prefix = max((w for key, w in index.items() if key.startswith(word)), default=0)
                if not prefix:
                    break
                score += prefix
        else:
            ranked.append((-score, c.title.casefold(), c))
    return [c for _, _, c in sorted(ranked, key=lambda row: row[:2])]
