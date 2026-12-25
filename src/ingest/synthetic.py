"""Generate synthetic ERP data for a regional HVAC distributor.

At full scale: 18 branches, about $230M a year, ~12,500 SKUs, ~3,600
customers, ~80 vendors and about 1.9M order lines from January 2024 to
``END_DATE``. The company, its customers and every order are made up. Its size,
product mix, seasonality, margins and price history are modelled on published
figures from real distributors and manufacturers; data/sources/README.md lists
them. Products come from ``src.ingest.catalog``.
"""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from src.ingest.catalog import (
    BRAND_SHARE,
    EQUIPMENT,
    build_catalog,
    build_suppliers,
)

START_DATE = date(2024, 1, 2)
# Fixed rather than "today" so the same seed always gives the same data.
END_DATE = date(2026, 12, 23)
ORDERS_AT_FULL_SCALE = 660_000
CUSTOMERS_AT_FULL_SCALE = 3_600

# (id, name, city, state, region, share of orders, cooling, heating, heat-pump share, nearby places)
WAREHOUSES: list[tuple] = [
    ("WH-ATL", "Atlanta DC", "Atlanta", "GA", "Southeast", 0.105, 1.0, 0.8, 0.40, ["Atlanta", "Marietta", "Decatur", "Alpharetta", "Lawrenceville", "Roswell"]),
    ("WH-DAL", "Dallas DC", "Dallas", "TX", "Southwest", 0.095, 1.2, 0.7, 0.28, ["Dallas", "Fort Worth", "Plano", "Garland", "Arlington", "Denton"]),
    ("WH-PHX", "Phoenix DC", "Phoenix", "AZ", "West", 0.080, 1.35, 0.3, 0.45, ["Phoenix", "Mesa", "Chandler", "Glendale", "Tempe", "Peoria"]),
    ("WH-CHI", "Chicago DC", "Chicago", "IL", "Midwest", 0.080, 0.6, 1.8, 0.08, ["Chicago", "Naperville", "Aurora", "Joliet", "Elgin", "Schaumburg"]),
    ("WH-CHA", "Charlotte DC", "Charlotte", "NC", "Southeast", 0.080, 0.95, 0.9, 0.48, ["Charlotte", "Concord", "Gastonia", "Huntersville", "Matthews", "Monroe"]),
    ("WH-SAV", "Savannah Branch", "Savannah", "GA", "Southeast", 0.032, 1.15, 0.4, 0.55, ["Savannah", "Pooler", "Brunswick", "Hinesville", "Statesboro"]),
    ("WH-RAL", "Raleigh Branch", "Raleigh", "NC", "Southeast", 0.055, 0.95, 0.9, 0.50, ["Raleigh", "Durham", "Cary", "Wake Forest", "Garner"]),
    ("WH-GVL", "Greenville Branch", "Greenville", "SC", "Southeast", 0.038, 0.95, 0.9, 0.50, ["Greenville", "Spartanburg", "Anderson", "Greer", "Easley"]),
    ("WH-NSH", "Nashville Branch", "Nashville", "TN", "Southeast", 0.050, 0.9, 1.1, 0.42, ["Nashville", "Franklin", "Murfreesboro", "Hendersonville", "Clarksville"]),
    ("WH-BHM", "Birmingham Branch", "Birmingham", "AL", "Southeast", 0.040, 1.0, 0.8, 0.47, ["Birmingham", "Hoover", "Tuscaloosa", "Pelham", "Trussville"]),
    ("WH-JAX", "Jacksonville Branch", "Jacksonville", "FL", "Southeast", 0.042, 1.25, 0.2, 0.70, ["Jacksonville", "St. Augustine", "Orange Park", "Gainesville"]),
    ("WH-ORL", "Orlando Branch", "Orlando", "FL", "Southeast", 0.055, 1.35, 0.1, 0.72, ["Orlando", "Kissimmee", "Sanford", "Lakeland", "Winter Park"]),
    ("WH-TPA", "Tampa Branch", "Tampa", "FL", "Southeast", 0.055, 1.35, 0.1, 0.72, ["Tampa", "St. Petersburg", "Clearwater", "Brandon", "Sarasota"]),
    ("WH-HOU", "Houston Branch", "Houston", "TX", "Southwest", 0.065, 1.35, 0.4, 0.25, ["Houston", "Katy", "Sugar Land", "Pasadena", "Conroe"]),
    ("WH-SAT", "San Antonio Branch", "San Antonio", "TX", "Southwest", 0.045, 1.3, 0.4, 0.30, ["San Antonio", "New Braunfels", "Boerne", "Schertz"]),
    ("WH-LAS", "Las Vegas Branch", "Las Vegas", "NV", "West", 0.035, 1.35, 0.4, 0.18, ["Las Vegas", "Henderson", "North Las Vegas", "Boulder City"]),
    ("WH-IND", "Indianapolis Branch", "Indianapolis", "IN", "Midwest", 0.025, 0.65, 1.7, 0.12, ["Indianapolis", "Carmel", "Fishers", "Greenwood", "Noblesville"]),
    ("WH-CMH", "Columbus Branch", "Columbus", "OH", "Midwest", 0.023, 0.65, 1.7, 0.10, ["Columbus", "Dublin", "Westerville", "Grove City", "Newark"]),
]
_REGION_DC = {"Southeast": 0, "Southwest": 1, "West": 2, "Midwest": 3}

SEGMENTS = ["Residential Contractor", "Commercial Contractor", "Property Manager", "Builder"]

# Monthly demand by season type, January to December.
_SEASON = {
    "cooling": [0.58, 0.60, 0.82, 1.02, 1.25, 1.45, 1.48, 1.35, 1.08, 0.88, 0.76, 0.73],
    "heating": [1.80, 1.50, 1.00, 0.60, 0.35, 0.25, 0.25, 0.35, 0.75, 1.40, 1.80, 1.95],
    "flat": [0.88, 0.88, 0.98, 1.02, 1.06, 1.10, 1.12, 1.08, 1.03, 1.02, 0.93, 0.90],
}

# What an order looks like, by job. Each line: (category, sub-types or None, chance it is
# on the order, average quantity). "System" lines share the job's brand, size and refrigerant.
_INSTALL = [("Copper", ["Line Set"], 0.42, 1.0), ("Supply", ["Equipment Pad"], 0.35, 1.0), ("Electrical", ["Whip"], 0.40, 1.0),
            ("Electrical", ["Disconnect"], 0.40, 1.0), ("Thermostat", None, 0.35, 1.0), ("Supply", ["Condensate"], 0.25, 1.2)]
BASKETS: dict[str, dict] = {
    "ac_changeout": {"share": 0.063, "season": "cooling", "segments": [1.0, 0.4, 0.4, 2.2], "lines": [
        ("AirConditioner", "system", 1.0, 1), ("Coil", "system", 0.82, 1), ("Furnace", "system", 0.34, 1), *_INSTALL]},
    "hp_changeout": {"share": 0.062, "season": "cooling", "segments": [1.0, 0.4, 0.5, 1.8], "lines": [
        ("HeatPump", "system", 1.0, 1), ("AirHandler", "system", 0.88, 1), *_INSTALL]},
    "furnace_changeout": {"share": 0.034, "season": "heating", "segments": [1.0, 0.3, 0.4, 1.4], "lines": [
        ("Furnace", "system", 1.0, 1), ("Supply", ["PVC & Venting"], 0.6, 4), ("Thermostat", None, 0.4, 1), ("Filter", None, 0.2, 1),
        ("Ductwork", ["Plenum"], 0.35, 1), ("Supply", ["Tape & Mastic"], 0.3, 1.5)]},
    "package_unit": {"share": 0.010, "season": "cooling", "segments": [1.0, 0.7, 0.9, 0.2], "lines": [
        ("PackageUnit", ["Residential Package"], 1.0, 1), ("Electrical", ["Disconnect"], 0.4, 1), ("Thermostat", None, 0.4, 1)]},
    "rooftop": {"share": 0.0055, "season": "flat", "segments": [0.1, 1.6, 0.7, 0.05], "lines": [
        ("PackageUnit", ["Light Commercial RTU"], 1.0, 1.15), ("Supply", ["Curb & Roof"], 0.35, 1.1), ("Filter", None, 0.4, 2)]},
    "mini_split": {"share": 0.024, "season": "flat", "segments": [1.0, 0.7, 0.6, 0.5], "lines": [
        ("MiniSplit", None, 1.0, 1.25), ("Supply", ["Line Set Cover"], 0.6, 3), ("Copper", ["Line Set"], 0.5, 1.1),
        ("Electrical", ["Whip", "Disconnect"], 0.5, 1.1), ("Supply", ["Condensate Pump"], 0.2, 1)]},
    "cooling_service": {"share": 0.235, "season": "cooling", "segments": [1.0, 0.8, 1.2, 0.05], "lines": [
        ("Capacitor", None, 0.62, 3.2), ("Capacitor", None, 0.25, 2.5), ("Contactor", None, 0.40, 2.2), ("Motor", ["Condenser Fan"], 0.33, 1.1),
        ("Refrigerant", "gas", 0.16, 1.4), ("ServicePart", ["TXV", "Fan Blade", "Reversing Valve", "Temperature Sensor", "Transformer"], 0.14, 1.1),
        ("Motor", ["ECM Blower", "Blower"], 0.15, 1), ("ControlBoard", None, 0.10, 1), ("Compressor", None, 0.055, 1),
        ("Coil", ["Condenser"], 0.015, 1), ("Chemical", None, 0.12, 1.6), ("Refrigeration", ["Filter Drier"], 0.15, 1.5)]},
    "heating_service": {"share": 0.115, "season": "heating", "segments": [1.0, 0.6, 1.2, 0.05], "lines": [
        ("GasIgnition", None, 0.75, 1.5), ("GasIgnition", None, 0.35, 1.4), ("Motor", ["Inducer"], 0.28, 1), ("Motor", ["ECM Blower", "Blower"], 0.22, 1),
        ("ControlBoard", None, 0.30, 1), ("Capacitor", None, 0.15, 2), ("ServicePart", ["Heat Exchanger", "Blower Wheel"], 0.05, 1), ("Thermostat", None, 0.15, 1.1)]},
    "refrigerant": {"share": 0.075, "season": "cooling", "segments": [1.0, 1.2, 0.5, 0.1], "lines": [
        ("Refrigerant", "gas", 1.0, 1.9), ("Refrigeration", ["Filter Drier"], 0.2, 3), ("Chemical", None, 0.15, 2), ("Supply", ["Brazing"], 0.15, 1.2)]},
    "ductwork": {"share": 0.150, "season": "flat", "segments": [1.0, 0.8, 0.3, 3.0], "lines": [
        ("Ductwork", ["Flex Duct"], 0.7, 4), ("Ductwork", ["Sheet Metal Fitting", "Boot"], 0.8, 6), ("Ductwork", ["Sheet Metal Fitting", "Boot"], 0.5, 5),
        ("Grille", None, 0.7, 5), ("Grille", None, 0.4, 3), ("Supply", ["Tape & Mastic", "Installation Sundries"], 0.5, 2), ("Ductwork", ["Duct Board & Wrap", "Plenum"], 0.3, 2)]},
    "rough_in": {"share": 0.085, "season": "flat", "segments": [1.0, 1.0, 0.4, 2.0], "lines": [
        ("Copper", ["Fitting", "Press Fitting"], 0.6, 8), ("Copper", ["ACR Tube", "Line Set"], 0.6, 2), ("Electrical", None, 0.6, 2), ("Supply", ["Brazing"], 0.3, 1.2),
        ("Supply", ["PVC & Venting"], 0.5, 8), ("Supply", ["Condensate Pump", "Condensate", "Line Set Cover"], 0.4, 2), ("Refrigeration", ["Filter Drier"], 0.2, 2)]},
    "maintenance": {"share": 0.085, "season": "flat", "segments": [1.0, 1.1, 3.0, 0.1], "lines": [
        ("Filter", None, 0.75, 3), ("Filter", None, 0.35, 2), ("Chemical", None, 0.35, 2), ("Supply", ["Belt"], 0.25, 3), ("Capacitor", None, 0.2, 2),
        ("Supply", ["Condensate Pump", "Condensate"], 0.2, 1.5), ("IAQ", None, 0.12, 1.2)]},
    "refrigeration": {"share": 0.028, "season": "flat", "segments": [0.15, 2.5, 0.4, 0.0], "lines": [
        ("Refrigeration", ["Defrost Timer", "Temperature Control", "Pressure Control", "Solenoid Valve"], 0.6, 1.3), ("Refrigeration", ["TXV", "Filter Drier"], 0.5, 1.5),
        ("Refrigeration", ["Unit Cooler"], 0.13, 1.2), ("Refrigeration", ["Condensing Unit"], 0.13, 1), ("Refrigerant", "refrigeration_gas", 0.4, 1.8), ("Refrigeration", ["Walk-In Hardware"], 0.2, 1.5)]},
    "tools_iaq": {"share": 0.0275, "season": "flat", "segments": [1.0, 0.9, 0.3, 0.1], "lines": [
        ("Tool", None, 0.75, 1.1), ("IAQ", None, 0.3, 1.1), ("Thermostat", ["Smart Wi-Fi", "Programmable"], 0.4, 1.6)]},
}
_CHANGEOUTS = {"ac_changeout", "hp_changeout", "furnace_changeout", "package_unit", "rooftop"}

# ---------------------------------------------------------------------------
# Prices
# ---------------------------------------------------------------------------

_EQUIP = ["AirConditioner", "HeatPump", "AirHandler", "Coil", "Furnace", "PackageUnit"]
_MANUFACTURER_CHANGES: list[tuple[date, list[str], list[str] | None, str, float, str]] = [
    # (effective, manufacturers, categories or None for all, model prefixes, percent, reason)
    (date(2024, 2, 1), ["Goodman", "Amana", "Daikin"], _EQUIP, "", 7.0, "Annual equipment increase"),
    (date(2024, 2, 5), ["Lennox"], None, "", 6.0, "Annual increase"),
    (date(2024, 3, 4), ["Carrier", "Bryant", "Heil"], None, "", 6.0, "Annual increase"),
    (date(2025, 2, 1), ["Trane", "American Standard"], _EQUIP, "", 6.0, "A2L model-year increase"),
    (date(2025, 2, 1), ["Lennox"], ["AirConditioner", "HeatPump", "AirHandler", "Coil"], "ML14K,ML17,ML18,XP25,CBK45,CK40", 3.5,
     "R-454B models; aluminum / Section 232 pass-through"),
    (date(2025, 3, 17), ["Carrier"], ["AirConditioner", "HeatPump", "PackageUnit"], "24ABC6,24ANB7,25HCC5,38MGRQ", 4.2, "Section 301 pass-through on controls"),
    (date(2025, 4, 1), ["Goodman", "Amana", "Daikin"], _EQUIP, "", 8.0, "Tariff-related increase"),
    (date(2025, 4, 22), ["Mueller", "Cerro", "JMF"], None, "", 9.0, "Copper tube increase"),
    (date(2025, 5, 1), ["Goodman", "Amana", "Daikin"], _EQUIP, "", 7.0, "Second tariff-related increase"),
    (date(2025, 5, 19), ["Copeland"], None, "", 9.0, "Tariff-related increase"),
    (date(2025, 6, 2), ["Carrier", "Bryant"], ["Coil"], "", 3.0, "Evaporator coil update"),
    (date(2025, 9, 8), ["Mueller", "RLS"], ["Copper"], "", 5.0, "Section 232 copper pass-through"),
    (date(2025, 10, 6), ["Copeland"], None, "", 5.0, "Mid-year increase"),
    (date(2026, 1, 1), ["Trane", "American Standard"], None, "", 5.0, "Annual increase"),
    (date(2026, 2, 16), ["Lennox"], None, "", 7.0, "Annual increase"),
    (date(2026, 3, 2), ["Goodman", "Amana", "Daikin"], None, "", 6.0, "Annual increase"),
    (date(2026, 8, 3), ["Goodman", "Amana", "Daikin"], _EQUIP, "", 5.0, "Mid-year increase"),
    (date(2026, 10, 5), ["Carrier", "Bryant", "Heil"], _EQUIP, "", 8.0, "Residential equipment increase"),
]
_GAS_DATES = [date(2024, 1, 2), date(2024, 8, 15), date(2024, 12, 15), date(2025, 2, 25), date(2025, 4, 25), date(2025, 6, 15),
              date(2025, 8, 15), date(2025, 10, 15), date(2025, 12, 15), date(2026, 5, 15), date(2026, 12, 23)]
# Online retail price per cylinder on those dates. R-454B before 2025 is set to match
# the premium in our 2024 bulletins, and its 2025 peak is cut to trade-press levels.
_GAS_PRICE = {
    "R-410A": [262, 254, 232, 225, 208, 285, 265, 242, 229, 259, 217], "R-454B": [250, 255, 255, 420, 690, 980, 800, 615, 530, 489, 409],
    "R-32": [350, 349, 315, 310, 310, 349, 342, 287, 249, 239, 219], "R-22": [780, 785, 750, 743, 597, 599, 619, 549, 449, 599, 899],
    "R-134a": [270, 275, 262, 262, 254, 289, 300, 338, 288, 369, 329], "R-404A": [370, 375, 348, 369, 320, 380, 339, 335, 330, 325, 319],
    "R-407C": [320, 323, 305, 302, 280, 325, 315, 288, 265, 329, 319], "R-448A": [340, 340, 339, 326, 326, 360, 350, 318, 305, 349, 349],
    "R-449A": [330, 330, 330, 318, 318, 350, 340, 312, 301, 310, 299], "R-1234yf": [510, 499, 449, 449, 449, 449, 449, 393, 393, 390, 379],
}
_GAS_MIX = {  # share of cylinders sold at the start of 2024, 2025, 2026 and the end of 2026
    "R-410A": [0.70, 0.67, 0.58, 0.52], "R-22": [0.12, 0.10, 0.08, 0.07], "R-454B": [0.0, 0.03, 0.14, 0.21], "R-32": [0.02, 0.04, 0.09, 0.11],
    "R-407C": [0.06, 0.06, 0.05, 0.04], "R-134a": [0.08, 0.08, 0.05, 0.04], "R-1234yf": [0.02, 0.02, 0.01, 0.01],
}
_REFRIGERATION_GAS_MIX = {"R-404A": [0.45, 0.42, 0.36, 0.30], "R-448A": [0.25, 0.28, 0.32, 0.36], "R-449A": [0.12, 0.13, 0.17, 0.20], "R-134a": [0.18, 0.17, 0.15, 0.14]}
_MIX_DATES = [date(2024, 1, 2), date(2025, 1, 1), date(2026, 1, 1), date(2026, 12, 23)]

# Customer price tiers: discount off list for equipment, parts and refrigerant.
_TIERS = {"A": (0.135, 0.29, 0.09), "B": (0.105, 0.21, 0.06), "C": (0.07, 0.12, 0.03)}


def _day(d: date) -> int:
    return (d - START_DATE).days


N_DAYS = (END_DATE - START_DATE).days + 1


def _price_changes(rng: np.random.Generator, skus: pd.DataFrame) -> pd.DataFrame:
    """One row per manufacturer, category and date. Makers without a researched
    increase get a typical annual one."""
    made_by = skus.groupby("manufacturer")["category"].unique()
    rows = []
    for effective, makers, categories, lines, pct, note in _MANUFACTURER_CHANGES:
        rows += [(effective, m, c, lines, pct, note) for m in makers for c in sorted(made_by[m]) if categories is None or c in categories]
    named = {m for change in _MANUFACTURER_CHANGES for m in change[1]}
    for m in sorted(set(made_by.index) - named):
        for year, pct in ((2024, 3.0), (2025, 5.0), (2026, 3.5)):
            effective = date(year, int(rng.integers(1, 6)), 1)
            pct_m = round(float(pct + rng.normal(0, 1.0)) * 2) / 2
            rows += [(effective, m, c, "", pct_m, "Annual increase") for c in sorted(made_by[m]) if c != "Refrigerant"]
    cols = ["effective_date", "manufacturer", "category", "product_line", "pct_change", "note"]
    return pd.DataFrame(rows, columns=cols).sort_values(cols[:3], ignore_index=True)


def _price_index(skus: pd.DataFrame, changes: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Price history relative to today's price: (group of each SKU, index[group, day])."""
    by_key: dict[tuple, list] = {}
    for c in changes.itertuples():
        by_key.setdefault((c.manufacturer, c.category), []).append(c)
    groups: dict[tuple, int] = {}
    index: list[np.ndarray] = []
    sku_group = np.empty(len(skus), dtype=int)
    for i, s in enumerate(skus.itertuples()):
        if s.category == "Refrigerant":
            key: tuple = (s.refrigerant,)
        else:
            key = tuple((c.effective_date, c.pct_change) for c in by_key.get((s.manufacturer, s.category), [])
                        if not c.product_line or s.mfr_part_number.startswith(tuple(c.product_line.split(","))))
        if key not in groups:
            groups[key] = len(index)
            if s.category == "Refrigerant":
                prices = _GAS_PRICE[s.refrigerant]
                index.append(np.interp(np.arange(N_DAYS), [_day(d) for d in _GAS_DATES], prices) / prices[-1])
            else:
                level = np.ones(N_DAYS)
                for effective, pct in key:
                    level[: max(0, _day(effective))] /= 1 + pct / 100
                index.append(level)
        sku_group[i] = groups[key]
    return sku_group, np.array(index)


# ---------------------------------------------------------------------------
# Customers
# ---------------------------------------------------------------------------

_SURNAMES = [
    "Abbott", "Alvarez", "Amato", "Baird", "Barlow", "Beasley", "Bowden", "Brannon", "Bricker", "Cagle", "Calloway", "Cantrell", "Carver", "Castillo",
    "Chapman", "Coker", "Coleman", "Crenshaw", "Dalton", "Dawson", "Delgado", "Dempsey", "Dobbs", "Doyle", "Driscoll", "Eason", "Eldridge", "Escobar",
    "Farris", "Fields", "Finch", "Flores", "Foley", "Garner", "Garza", "Gentry", "Gibbs", "Goss", "Granger", "Grissom", "Guerrero", "Hadley", "Hale",
    "Hammond", "Hardin", "Hargrove", "Hatcher", "Hendrix", "Herrera", "Holcomb", "Holloway", "Hutto", "Ingram", "Jarvis", "Jennings", "Keller", "Kemp",
    "Kirby", "Knox", "Kowalski", "Lambert", "Landry", "Langley", "Lawson", "Ledford", "Lockhart", "Lowery", "Lujan", "Maddox", "Maldonado", "Massey",
    "McAllister", "McBride", "McKinney", "McNair", "Medina", "Mercer", "Mims", "Moreno", "Mosley", "Nash", "Navarro", "Neely", "Nolan", "Novak", "Ochoa",
    "Odom", "Orr", "Ortega", "Padgett", "Parrish", "Patel", "Pena", "Petty", "Pickett", "Pruitt", "Purvis", "Quinn", "Rainey", "Ramos", "Ransom",
    "Redmond", "Rhodes", "Rivas", "Roper", "Rowland", "Rutledge", "Salazar", "Sandoval", "Sawyer", "Schmidt", "Sexton", "Shelton", "Singleton",
    "Skinner", "Slater", "Solis", "Spivey", "Stanton", "Stokes", "Strickland", "Sutton", "Swanson", "Tate", "Tillman", "Trevino", "Tran", "Tucker",
    "Underwood", "Vance", "Vaughn", "Vega", "Walton", "Weaver", "Weeks", "Whitaker", "Wilcox", "Winslow", "Wooten", "Wyatt", "Yates", "York", "Zamora",
    "Zeller",
]
_BRANDISH = [
    "Summit", "Pinnacle", "Blue Sky", "Cornerstone", "Heritage", "Liberty", "Patriot", "Premier", "Precision", "Reliable", "Evergreen", "Lakeside",
    "Magnolia", "Peachtree", "Southern", "Northside", "Westgate", "Eagle", "Falcon", "Ironwood", "Redwood", "Three Rivers", "All Season", "Four Seasons",
    "True North", "Integrity", "Keystone", "Legacy", "Coastal", "Prairie", "Metro", "Capital", "Guardian", "Beacon", "Bluebird", "Cardinal", "Sunrise",
    "Highland", "Riverbend",
]
_NAME_ENDINGS = {
    "Residential Contractor": ["Heating & Air", "Heating & Cooling", "Heating & Air Conditioning", "Air Conditioning", "Comfort Systems", "HVAC", "Air", "Heat & Air",
                               "Plumbing, Heating & Air", "Climate Control", "Home Services", "& Sons Heating & Air", "A/C & Heating", "Refrigeration & Air"],
    "Commercial Contractor": ["Mechanical", "Mechanical Contractors", "Mechanical Services", "Commercial HVAC", "Refrigeration", "Building Services", "HVAC/R Services", "Industrial Mechanical"],
    "Property Manager": ["Property Management", "Apartment Communities", "Realty Group", "Residential Communities", "Facilities Services", "Property Group"],
    "Builder": ["Homes", "Custom Homes", "Builders", "Construction", "Development Group", "Building Company"],
}


def _customers(rng: np.random.Generator, n: int) -> pd.DataFrame:
    wh = rng.choice(len(WAREHOUSES), n, p=np.array([w[5] for w in WAREHOUSES]) / sum(w[5] for w in WAREHOUSES))
    segment = rng.choice(4, n, p=[0.66, 0.19, 0.08, 0.07])
    size = rng.lognormal(0, 1.25, n) * np.array([1.0, 1.5, 0.9, 1.3])[segment]
    # Three key accounts, as a distributor this size usually has.
    key_accounts = rng.choice(np.flatnonzero(np.isin(wh, [0, 1, 2]) & (segment < 2)), 3, replace=False)
    size[key_accounts] = size.sum() * np.array([0.060, 0.032, 0.018])

    # Most accounts are old. Some opened during the data, and about 4% came with the
    # Hills Distribution book of business in November 2024.
    opened = np.array([date(2003, 1, 6) + timedelta(days=int(x)) for x in rng.beta(1.6, 1.1, n) * (START_DATE - date(2003, 1, 6)).days])
    new = rng.random(n) < 0.13
    new[key_accounts] = False
    opened[new] = [START_DATE + timedelta(days=int(x)) for x in rng.integers(10, N_DAYS - 60, new.sum())]
    hills = np.isin(wh, [3, 16, 17]) & (rng.random(n) < 0.30)
    opened[hills] = date(2024, 11, 4)
    last_day = np.where((rng.random(n) < 0.08) & (size < np.quantile(size, 0.9)) & ~new & ~hills, rng.integers(90, N_DAYS, n), N_DAYS)

    names, used = [], set()
    for i in range(n):
        endings = _NAME_ENDINGS[SEGMENTS[segment[i]]]
        while True:
            pick = rng.random()
            place = WAREHOUSES[wh[i]][9][rng.integers(len(WAREHOUSES[wh[i]][9]))]
            stem = str(rng.choice(_SURNAMES)) if pick < 0.62 else str(rng.choice(_BRANDISH)) if pick < 0.88 else place
            if rng.random() < 0.08:
                stem += f" & {rng.choice(_SURNAMES)}"
            name = f"{stem} {rng.choice(endings)}" + ("" if rng.random() < 0.72 else f" {rng.choice(['Inc.', 'LLC', 'Co.'])}")
            if name not in used and "& & " not in name:
                break
        used.add(name)
        names.append(name)

    rank = size.argsort().argsort() / n
    tier = np.where(rank > 0.9, "A", np.where(rank > 0.55, "B", "C"))
    limit = np.clip(np.round(size / np.median(size) * 12_000 / 5_000) * 5_000, 2_500, 1_500_000).astype(int)
    terms = np.where(tier == "C", rng.choice(["Net 30", "Credit Card", "COD"], n, p=[0.62, 0.28, 0.10]), rng.choice(["1% 10th, Net 30", "Net 30"], n, p=[0.6, 0.4]))
    return pd.DataFrame({
        "id": [f"CUS-{i + 1:04d}" for i in range(n)], "name": names, "segment": [SEGMENTS[s] for s in segment],
        "region": [WAREHOUSES[w][4] for w in wh], "primary_warehouse_id": [WAREHOUSES[w][0] for w in wh],
        "city": [WAREHOUSES[w][9][rng.integers(len(WAREHOUSES[w][9]))] for w in wh], "state": [WAREHOUSES[w][3] for w in wh],
        "price_tier": tier, "payment_terms": terms, "credit_limit": limit, "account_opened": opened,
        "account_source": np.where(hills, "Hills Distribution", "Direct"),
        # Used to generate orders, then dropped.
        "wh": wh, "seg": segment, "size": size, "first_day": [_day(d) for d in opened], "last_day": last_day,
        "brand": rng.choice(len(BRAND_SHARE), n, p=np.array(list(BRAND_SHARE.values()))),
    })


# ---------------------------------------------------------------------------
# Orders
# ---------------------------------------------------------------------------


def _pick(rng: np.random.Generator, item_key: np.ndarray, weight: np.ndarray, want_key: np.ndarray) -> np.ndarray:
    """For each wanted key, draw one item with that key in proportion to its
    weight. Returns item positions, or -1 where no item has the key."""
    n_keys = int(max(item_key.max(), want_key.max(initial=0))) + 1
    order = np.argsort(item_key, kind="stable")
    cum = np.concatenate([[0.0], np.cumsum(weight[order])])
    bounds = np.searchsorted(item_key[order], np.arange(n_keys + 1))
    low, high = cum[bounds[want_key]], cum[bounds[want_key + 1]]
    draw = low + rng.random(len(want_key)) * (high - low)
    pos = np.clip(np.searchsorted(cum, draw, side="right") - 1, 0, len(order) - 1)
    return np.where(high > low, order[pos], -1)


def _mix_draw(rng: np.random.Generator, mix: dict[str, list[float]], days: np.ndarray) -> np.ndarray:
    """Draw a position in ``mix`` for each day, with shares that shift over time."""
    shares = np.array([np.interp(days, [_day(d) for d in _MIX_DATES], v) for v in mix.values()])
    cum = np.cumsum(shares / shares.sum(axis=0), axis=0)
    return (rng.random(len(days)) > cum).sum(axis=0)


def _holidays() -> set[date]:
    out = set()
    for year in range(START_DATE.year, END_DATE.year + 1):
        may31, sep1, nov1 = date(year, 5, 31), date(year, 9, 1), date(year, 11, 1)
        out |= {date(year, 1, 1), date(year, 7, 4), date(year, 12, 25), may31 - timedelta(days=may31.weekday()),
                sep1 + timedelta(days=-sep1.weekday() % 7), nov1 + timedelta(days=(3 - nov1.weekday()) % 7 + 21)}
    return out


def _order_headers(rng: np.random.Generator, customers: pd.DataFrame, n_orders: int) -> pd.DataFrame:
    days = [START_DATE + timedelta(days=i) for i in range(N_DAYS)]
    month = np.array([d.month - 1 for d in days])
    week = np.arange(N_DAYS) // 7
    closed = _holidays()
    weekday = np.array([0.0 if d in closed else (1.15, 1.10, 1.05, 1.02, 0.98, 0.16, 0.0)[d.weekday()] for d in days])
    # Equipment: stocking up ahead of the refrigerant change in late 2024, then a weak 2025.
    marks = [_day(d) for d in (date(2024, 1, 2), date(2024, 9, 1), date(2024, 12, 1), date(2025, 2, 15), date(2025, 12, 1), date(2026, 6, 1), END_DATE)]
    equipment_trend = np.interp(np.arange(N_DAYS), marks, [1.0, 1.02, 1.22, 0.93, 0.84, 0.85, 0.85])
    parts_trend = np.interp(np.arange(N_DAYS), [0, N_DAYS], [0.97, 1.09])

    regions = {r: i for i, r in enumerate(_REGION_DC)}
    weather = {s: np.exp(rng.normal(0, 0.13, (len(regions), week[-1] + 1))) for s in ("cooling", "heating")}
    weather["flat"] = np.ones((len(regions), week[-1] + 1))
    rate = np.zeros((len(BASKETS), len(WAREHOUSES), N_DAYS))
    for b, (name, basket) in enumerate(BASKETS.items()):
        season = np.array(_SEASON[basket["season"]])
        for w, (_, _, _, _, region, share, cooling, heating, heat_pump, _) in enumerate(WAREHOUSES):
            climate = {"cooling": cooling, "heating": heating, "flat": 1.0}[basket["season"]]
            if name in ("ac_changeout", "hp_changeout"):
                climate *= 2 * (heat_pump if name == "hp_changeout" else 1 - heat_pump)
            trend = equipment_trend if name in _CHANGEOUTS - {"furnace_changeout"} else parts_trend
            rate[b, w] = basket["share"] * share * climate * season[month] * weather[basket["season"]][regions[region], week] * trend * weekday
    cell = rng.choice(rate.size, n_orders, p=(rate / rate.sum()).ravel())
    basket, home, day = np.unravel_index(cell, rate.shape)

    affinity = np.array([b["segments"] for b in BASKETS.values()])
    size, seg, wh = customers["size"].to_numpy(), customers["seg"].to_numpy(), customers["wh"].to_numpy()
    first, last = customers["first_day"].to_numpy(), customers["last_day"].to_numpy()
    always = (first <= 0) & (last == N_DAYS)
    who = np.empty(n_orders, dtype=int)
    for b in range(len(BASKETS)):
        rows = np.flatnonzero(basket == b)
        weight = size * affinity[b][seg]
        who[rows] = _pick(rng, wh, weight, home[rows])
        gone = rows[(day[rows] < first[who[rows]]) | (day[rows] >= last[who[rows]])]
        who[gone] = _pick(rng, wh, weight * always, home[gone])

    # A few orders ship from the region's distribution centre instead of the home branch.
    dc = np.array([_REGION_DC[w[4]] for w in WAREHOUSES])
    ship = np.where(rng.random(n_orders) < 0.05, dc[home], home)
    online = np.interp(day, [0, N_DAYS], [0.29, 0.38])
    u = rng.random(n_orders)
    channel = np.where(u < online, "Online", np.where(u < online + 0.42, "Counter", np.where(u < online + 0.54, "Phone", "Inside Sales")))
    headers = pd.DataFrame({"day": day, "basket": basket, "customer": who, "home": home, "wh": ship, "channel": channel})
    return headers[headers["customer"] >= 0].sort_values("day", kind="stable", ignore_index=True)


def _order_lines(rng: np.random.Generator, skus: pd.DataFrame, customers: pd.DataFrame, orders: pd.DataFrame) -> pd.DataFrame:
    brands = {b: i for i, b in enumerate([*BRAND_SHARE, "Aspen", "ADP"])}
    sku_brand = skus["manufacturer"].map(brands).fillna(-1).astype(int).to_numpy()
    category, sub = skus["category"].to_numpy(), skus["sub_type"].to_numpy()
    gas = skus["refrigerant"].fillna("").to_numpy()
    is_a2l = np.isin(gas, ["R-454B", "R-32"])
    size_no = skus["capacity_tons"].fillna(0).mul(2).round().astype(int).to_numpy()  # half-tons
    high_afue = sub == "95%+ AFUE"
    pop = skus["pop"].to_numpy() * np.where(np.isin(category, ["PackageUnit"]), skus["manufacturer"].map(BRAND_SHARE).fillna(0.1) * 5, 1)
    launch = np.array([_day(d) if d else -1 for d in skus["launch"]])

    day = orders["day"].to_numpy()
    n = len(orders)
    # What the job needs: most contractors stick to one brand.
    brand = np.where(rng.random(n) < 0.72, customers["brand"].to_numpy()[orders["customer"]], rng.choice(len(BRAND_SHARE), n, p=list(BRAND_SHARE.values())))
    half_tons = rng.choice([3, 4, 5, 6, 7, 8, 10], n, p=[0.06, 0.16, 0.18, 0.24, 0.10, 0.14, 0.12])
    a2l_marks = [_day(d) for d in (date(2024, 8, 31), date(2024, 9, 1), date(2024, 12, 1), date(2025, 1, 15), date(2025, 4, 1), date(2025, 7, 1), date(2025, 12, 31), END_DATE)]
    a2l = rng.random(n) < np.interp(day, a2l_marks, [0, 0.02, 0.10, 0.22, 0.50, 0.72, 0.90, 0.975])
    warm = np.array([w[7] < 1.0 for w in WAREHOUSES])[orders["home"]]
    high = rng.random(n) < np.where(warm, 0.35, 0.78)
    builder = customers["seg"].to_numpy()[orders["customer"]] == 3
    units = np.where(builder, rng.geometric(0.45, n), np.where(rng.random(n) < 0.06, 2, 1))

    parts = []
    basket = orders["basket"].to_numpy()
    for b, (name, spec) in enumerate(BASKETS.items()):
        rows = np.flatnonzero(basket == b)
        for cat, kinds, chance, mean_qty in spec["lines"]:
            r = rows[rng.random(len(rows)) < chance]
            if not len(r):
                continue
            weight = pop * (category == cat)
            if kinds == "system":
                b_r = brand[r]
                if cat == "Coil":
                    b_r = np.where(rng.random(len(r)) < 0.12, rng.integers(len(BRAND_SHARE), len(brands), len(r)), b_r)
                if cat == "Furnace":
                    item, want = sku_brand * 2 + high_afue, b_r * 2 + high[r]
                else:
                    item, want = (sku_brand * 2 + is_a2l) * 20 + size_no, (b_r * 2 + a2l[r]) * 20 + half_tons[r]
                weight = weight * (sku_brand >= 0) * (sub != "Condenser")
                item = np.where(weight > 0, item, 0)
            elif kinds in ("gas", "refrigeration_gas"):
                mix = _GAS_MIX if kinds == "gas" else _REFRIGERATION_GAS_MIX
                codes = {g: i for i, g in enumerate(mix)}
                item = np.array([codes.get(g, len(codes)) for g in gas])
                want = _mix_draw(rng, mix, day[r])
            elif cat in ("PackageUnit", "MiniSplit"):
                weight = weight * (np.isin(sub, kinds) if kinds else 1)
                item, want = is_a2l.astype(int), a2l[r].astype(int)
            else:
                weight = weight * (np.isin(sub, kinds) if kinds else 1)
                item, want = np.zeros(len(skus), dtype=int), np.zeros(len(r), dtype=int)
            picked = _pick(rng, item.astype(int), weight, want.astype(int))
            qty = rng.geometric(1 / mean_qty, len(r)) if mean_qty > 1 else np.ones(len(r), dtype=int)
            if name in _CHANGEOUTS and mean_qty == 1:
                qty = units[r]
            ok = (picked >= 0) & (day[r] >= launch[picked])
            parts.append(pd.DataFrame({"order": r[ok], "sku": picked[ok], "qty": qty[ok]}))
    lines = pd.concat(parts, ignore_index=True).drop_duplicates(["order", "sku"])
    return lines.sort_values("order", kind="stable", ignore_index=True)


def _orders(rng: np.random.Generator, skus: pd.DataFrame, customers: pd.DataFrame, changes: pd.DataFrame, n_orders: int) -> pd.DataFrame:
    headers = _order_headers(rng, customers, n_orders)
    lines = _order_lines(rng, skus, customers, headers)
    h = headers.iloc[lines["order"]].reset_index(drop=True)
    sku, day, who = lines["sku"].to_numpy(), h["day"].to_numpy(), h["customer"].to_numpy()

    group, index = _price_index(skus, changes)
    level = index[group[sku], day]
    kind = np.where(skus["category"].isin(EQUIPMENT), 0, np.where(skus["category"] == "Refrigerant", 2, 1))[sku]
    tier = customers["price_tier"].map({t: i for i, t in enumerate(_TIERS)}).to_numpy()[who]
    discount = np.array(list(_TIERS.values()))[tier, kind] + rng.normal(0, 0.015, len(sku))
    price = np.round(skus["list_price"].to_numpy()[sku] * level * (1 - np.clip(discount, 0, 0.4)), 2)
    number = lines["order"].rank(method="dense").astype(int).to_numpy()
    dates = np.datetime64(START_DATE) + day.astype("timedelta64[D]")
    return pd.DataFrame({
        "order_id": np.char.add("ORD-", np.char.zfill(number.astype(str), 7)),
        "line_no": lines.groupby("order").cumcount() + 1,
        "order_date": np.datetime_as_string(dates, unit="D"),
        "customer_id": customers["id"].to_numpy()[who],
        "warehouse_id": np.array([w[0] for w in WAREHOUSES])[h["wh"]],
        "sku_id": skus["id"].to_numpy()[sku],
        "qty": lines["qty"],
        "unit_price": price,
        "extended_price": np.round(price * lines["qty"], 2),
        "unit_cost": np.round(skus["unit_cost"].to_numpy()[sku] * level, 2),
        "channel": h["channel"],
    })


def _inventory(rng: np.random.Generator, skus: pd.DataFrame, suppliers: pd.DataFrame, orders: pd.DataFrame) -> pd.DataFrame:
    """Stock on ``END_DATE``. Branches carry what they sold in the last year; the
    five distribution centres carry every active part. Equipment that sells once or
    twice a year at a location is special order, so it has no row there."""
    year_ago = (END_DATE - timedelta(days=365)).isoformat()
    sold = orders[orders["order_date"] > year_ago].groupby(["sku_id", "warehouse_id"], as_index=False)["qty"].sum()
    centres = [w[0] for w in WAREHOUSES[:5]]
    equipment = skus["category"].isin(EQUIPMENT)
    sold = sold[(sold["qty"] > 2) | ~sold["sku_id"].isin(skus.loc[equipment, "id"])]
    active = skus.loc[(skus["status"] == "Active") & ~equipment, "id"]
    everywhere = pd.MultiIndex.from_product([active, centres], names=["sku_id", "warehouse_id"]).to_frame(index=False)
    inv = sold.merge(everywhere, how="outer", on=["sku_id", "warehouse_id"]).fillna({"qty": 0})
    lead = skus.merge(suppliers, left_on="primary_supplier_id", right_on="id").set_index("id_x")["lead_time_days"]
    inv = inv.join(lead, on="sku_id").join(skus.set_index("id")[["status"]], on="sku_id")

    n = len(inv)
    daily = inv["qty"].to_numpy() / 365
    reorder = np.ceil(daily * (inv["lead_time_days"].to_numpy() + 14)).astype(int).clip(1)
    on_hand = np.round(reorder * 0.9 + daily * rng.gamma(2.2, 22, n) + rng.poisson(0.3, n)).astype(int)
    short = rng.random(n)
    on_hand = np.where(short < 0.03, 0, np.where(short < 0.10, (reorder * rng.uniform(0.1, 0.9, n)).astype(int), on_hand))
    # R-410A equipment is out of production: sell what is left, never reorder.
    ended = (inv["status"] == "Discontinued").to_numpy()
    on_hand = np.where(ended, rng.poisson(0.4 + daily * 60), on_hand)
    reorder = np.where(ended, 0, reorder)
    on_order = np.where((on_hand <= reorder) & ~ended, np.ceil(daily * 45 + 1), 0).astype(int)
    return pd.DataFrame({"sku_id": inv["sku_id"], "warehouse_id": inv["warehouse_id"], "qty_on_hand": on_hand, "reorder_point": reorder, "qty_on_order": on_order})


def reference_tables(seed: int = 42, scale: float = 1.0) -> tuple[np.random.Generator, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """(generator, SKUs, customers, price changes): everything that does not need
    orders. The document generator uses the same rows, so both agree."""
    rng = np.random.default_rng([seed, 2])
    skus = build_catalog(seed)
    customers = _customers(rng, max(500, int(CUSTOMERS_AT_FULL_SCALE * scale)))
    return rng, skus, customers, _price_changes(rng, skus)


def generate(out_dir: Path, seed: int = 42, scale: float = 1.0) -> None:
    """Write the ERP CSVs. ``scale`` shrinks orders and customers (tests use a small
    one); the catalog, vendors and branches are always complete."""
    out_dir.mkdir(parents=True, exist_ok=True)
    rng, skus, customers, changes = reference_tables(seed, scale)
    suppliers = build_suppliers()
    orders = _orders(rng, skus, customers, changes, int(ORDERS_AT_FULL_SCALE * scale))
    tables = {
        "suppliers": suppliers,
        "warehouses": pd.DataFrame([w[:5] for w in WAREHOUSES], columns=["id", "name", "city", "state", "region"]),
        "skus": skus.drop(columns=["launch", "pop"]),
        "customers": customers.drop(columns=["wh", "seg", "size", "first_day", "last_day", "brand"]),
        "orders": orders,
        "inventory": _inventory(rng, skus, suppliers, orders),
        "price_changes": changes,
    }
    for name, table in tables.items():
        table.to_csv(out_dir / f"{name}.csv", index=False)
    print(f"Wrote to {out_dir}: " + ", ".join(f"{len(t):,} {n}" for n, t in tables.items()))
