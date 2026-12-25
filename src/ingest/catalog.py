"""Product catalog and vendor list for the synthetic ERP data.

Part numbers follow the makers' published numbering patterns (tonnage, SEER2,
refrigerant, voltage...), and a core set are real published numbers. The rest
are generated from those patterns and have NOT been checked against a
manufacturer's catalog. Costs are estimates scaled from online retail prices.
See data/sources/README.md for what the data is based on.

Models named in the hand-authored documents (24ABC6, 4TWR8, ML17XC1, ...) use
the refrigerant those documents give them, even where the real product differs.
"""

from __future__ import annotations

import re
from datetime import date
from itertools import product

import numpy as np
import pandas as pd

# Share of list price that is margin, before customer-tier discounts.
GM_EQUIP, GM_PART, GM_GAS = 0.31, 0.47, 0.30
# Commodity lines earn less than GM_PART and fast-moving repair parts earn more.
GM_PARTS = {"Copper": 0.38, "Ductwork": 0.43, "Compressor": 0.42, "Coil": 0.40, "Tool": 0.40, "Thermostat": 0.42,
            "Capacitor": 0.60, "Contactor": 0.58, "GasIgnition": 0.55, "ControlBoard": 0.52, "ServicePart": 0.52, "Chemical": 0.52}

A2L_LAUNCH = date(2024, 9, 1)

# ---------------------------------------------------------------------------
# Vendors: (name, is_master, primary_category, payment_terms, lead_time_days, brands)
# The first 20 names are the original supplier list, in its original order.
# ---------------------------------------------------------------------------

SUPPLIERS: list[tuple[str, bool, str, str, int, list[str]]] = [
    ("Global Industries", True, "Ductwork", "2% 10, Net 30", 10, ["Global"]),
    ("MARS (Master)", True, "Capacitor", "2% 10, Net 30", 7, ["MARS", "AmRad"]),
    ("RE Michel", True, "Motor", "Net 30", 4, ["Fasco"]),
    ("ABCO Distribution", True, "Refrigerant", "Net 30", 5, ["Chemours"]),
    ("Johnstone Supply", True, "Contactor", "Net 30", 4, ["Siemens"]),
    ("Goodin Company", False, "Copper", "Net 30", 6, ["JMF"]),
    ("Munch's Supply", False, "Thermostat", "Net 30", 5, ["Ecobee"]),
    ("Carrier Enterprise", False, "AirConditioner", "Net 45", 12, ["Carrier", "Bryant", "Heil"]),
    ("Trane Supply", False, "HeatPump", "Net 45", 14, ["Trane", "American Standard"]),
    ("Lennox PartsPlus", False, "AirConditioner", "Net 30", 14, ["Lennox"]),
    ("Refrigeration Sales Corp", False, "Compressor", "Net 30", 8, ["Copeland"]),
    ("Gemaire Distributors", False, "Furnace", "Net 45", 12, ["Rheem"]),
    ("Baker Distributing", True, "Refrigeration", "Net 30", 9, ["Bohn"]),
    ("Coastal HVAC Supply", False, "Coil", "Net 30", 9, ["ADP"]),
    ("Northern HVAC Wholesale", False, "GasIgnition", "Net 30", 8, ["White-Rodgers"]),
    ("Pacific Coast Parts", False, "MiniSplit", "Net 30", 30, ["Gree"]),
    ("Shearer Supply", False, "Grille", "Net 30", 7, ["Shoemaker"]),
    ("Hills Distribution", False, "Furnace", "Net 30", 9, ["York"]),
    ("Team Air Distributing", False, "Ductwork", "Net 30", 6, ["Quietflex"]),
    ("Everflow Supplies", False, "Supply", "Net 30", 12, ["Everflow"]),
    # Direct manufacturer accounts
    ("Goodman Distribution", False, "AirConditioner", "Net 45", 10, ["Goodman", "Amana", "Daikin"]),
    ("Mitsubishi Electric Trane HVAC", False, "MiniSplit", "Net 45", 21, ["Mitsubishi"]),
    ("Fujitsu General America", False, "MiniSplit", "Net 45", 28, ["Fujitsu"]),
    ("LG Air Conditioning Technologies", False, "MiniSplit", "Net 45", 28, ["LG"]),
    ("MRCOOL", False, "MiniSplit", "Net 30", 21, ["MrCool"]),
    ("Packard", False, "Capacitor", "2% 10, Net 30", 6, ["Packard"]),
    ("Regal Rexnord", False, "Motor", "Net 45", 14, ["Genteq", "Century", "Marathon"]),
    ("Nidec Motor", False, "Motor", "Net 45", 14, ["US Motors"]),
    ("Resideo", False, "Thermostat", "Net 45", 10, ["Honeywell"]),
    ("Copeland Comfort Controls", False, "Thermostat", "Net 45", 10, ["Emerson"]),
    ("Google Nest Pro", False, "Thermostat", "Net 30", 10, ["Nest"]),
    ("Pro1 IAQ", False, "Thermostat", "Net 30", 9, ["Pro1"]),
    ("Braeburn Systems", False, "Thermostat", "Net 30", 9, ["Braeburn"]),
    ("Eaton", False, "Electrical", "Net 45", 10, ["Eaton"]),
    ("ICM Controls", False, "ControlBoard", "Net 30", 9, ["ICM"]),
    ("Supco", False, "Capacitor", "Net 30", 8, ["Supco"]),
    ("Danfoss", False, "Compressor", "Net 45", 21, ["Danfoss"]),
    ("Bristol Compressors", False, "Compressor", "Net 30", 21, ["Bristol"]),
    ("Parker Hannifin - Sporlan", False, "Refrigeration", "Net 45", 12, ["Sporlan"]),
    ("Heatcraft Refrigeration", False, "Refrigeration", "Net 45", 28, ["Larkin"]),
    ("Paragon Controls", False, "Refrigeration", "Net 30", 12, ["Paragon"]),
    ("Robertshaw - Ranco", False, "Refrigeration", "Net 30", 12, ["Ranco"]),
    ("Johnson Controls", False, "Refrigeration", "Net 45", 14, ["Johnson Controls"]),
    ("Kason Industries", False, "Refrigeration", "Net 30", 12, ["Kason"]),
    ("National Refrigerants", False, "Refrigerant", "Net 30", 6, ["National"]),
    ("Honeywell Refrigerants", False, "Refrigerant", "Net 30", 8, ["Solstice"]),
    ("Arkema", False, "Refrigerant", "Net 30", 8, ["Arkema"]),
    ("iGas USA", False, "Refrigerant", "Net 15", 10, ["iGas"]),
    ("A-Gas US", False, "Refrigerant", "Net 30", 7, ["A-Gas"]),
    ("Mueller Streamline", False, "Copper", "Net 30", 8, ["Mueller"]),
    ("Cerro Flow Products", False, "Copper", "Net 30", 9, ["Cerro"]),
    ("RLS Press Fittings", False, "Copper", "Net 30", 9, ["RLS"]),
    ("Southwire", False, "Electrical", "Net 30", 7, ["Southwire"]),
    ("Schneider Electric - Square D", False, "Electrical", "Net 45", 12, ["Square D"]),
    ("Intermatic", False, "Electrical", "Net 30", 12, ["Intermatic"]),
    ("Hart & Cooley", False, "Grille", "2% 10, Net 30", 10, ["Hart & Cooley"]),
    ("TruAire", False, "Grille", "Net 30", 14, ["TruAire"]),
    ("Thermaflex", False, "Ductwork", "Net 30", 9, ["Thermaflex"]),
    ("Johns Manville", False, "Ductwork", "Net 30", 12, ["Johns Manville"]),
    ("Royal Metal Products", False, "Ductwork", "Net 30", 6, ["Royal Metal"]),
    ("Flanders", False, "Filter", "Net 30", 8, ["Flanders"]),
    ("Glasfloss Industries", False, "Filter", "Net 30", 8, ["Glasfloss"]),
    ("Aprilaire", False, "IAQ", "Net 30", 10, ["Aprilaire"]),
    ("Fresh-Aire UV", False, "IAQ", "Net 30", 12, ["Fresh-Aire"]),
    ("Nu-Calgon", False, "Chemical", "2% 10, Net 30", 7, ["Nu-Calgon"]),
    ("Refrigeration Technologies", False, "Chemical", "Net 30", 8, ["Viper"]),
    ("Fieldpiece Instruments", False, "Tool", "Net 30", 9, ["Fieldpiece"]),
    ("Ritchie Engineering", False, "Tool", "Net 30", 10, ["Yellow Jacket"]),
    ("JB Industries", False, "Tool", "Net 30", 10, ["JB"]),
    ("Klein Tools", False, "Tool", "Net 30", 7, ["Klein"]),
    ("Milwaukee Tool", False, "Tool", "Net 30", 7, ["Milwaukee"]),
    ("Malco Products", False, "Tool", "Net 30", 9, ["Malco"]),
    ("DiversiTech", False, "Supply", "2% 10, Net 30", 7, ["DiversiTech"]),
    ("RectorSeal", False, "Supply", "Net 30", 8, ["RectorSeal"]),
    ("Little Giant - Franklin Electric", False, "Supply", "Net 30", 9, ["Little Giant"]),
    ("Harris Products Group", False, "Supply", "Net 30", 9, ["Harris"]),
    ("Berry Global - Nashua", False, "Supply", "Net 30", 8, ["Nashua"]),
    ("Charlotte Pipe", False, "Supply", "Net 30", 6, ["Charlotte Pipe"]),
    ("Aspen Manufacturing", False, "Coil", "Net 45", 14, ["Aspen"]),
    ("Browning Belts", False, "Supply", "Net 30", 9, ["Browning"]),
]

# Aftermarket lines are also bought through the master distributors.
_SECOND_SOURCES = ["Global Industries", "RE Michel", "Johnstone Supply", "Baker Distributing"]
_SINGLE_SOURCE = {
    "Carrier", "Bryant", "Heil", "Trane", "American Standard", "Lennox", "Goodman", "Amana",
    "Daikin", "Rheem", "York", "Mitsubishi", "Fujitsu", "LG", "MrCool", "Gree",
}

# Share of our equipment sales by brand.
BRAND_SHARE = {
    "Goodman": 0.21, "Carrier": 0.13, "Trane": 0.11, "Rheem": 0.13, "Lennox": 0.10,
    "Bryant": 0.06, "York": 0.07, "Amana": 0.06, "Daikin": 0.05, "American Standard": 0.04,
    "Heil": 0.04,
}

SIZES = [18, 24, 30, 36, 42, 48, 60]
SIZE_COST = dict(zip(SIZES, [0.82, 0.87, 0.93, 1.0, 1.12, 1.24, 1.45]))

# (brand, format, refrigerant, SEER2, 3-ton cost, popularity)
AC_LINES = [
    ("Goodman", "GSXN3N{t2}10", "R-410A", 13.4, 950, 3), ("Goodman", "GSXH50{t2}10", "R-410A", 15.2, 1240, 1),
    ("Goodman", "GLXS3BN{t2}10", "R-32", 13.4, 1070, 2), ("Goodman", "GLXS4BA{t2}10", "R-32", 14.3, 1170, 3),
    ("Goodman", "GLXS5BA{t2}10", "R-32", 15.2, 1390, 1),
    ("Amana", "ASXN3N{t2}10", "R-410A", 13.4, 1040, 2), ("Amana", "ASXH50{t2}10", "R-410A", 15.2, 1360, 1),
    ("Amana", "ALXS4BA{t2}10", "R-32", 14.3, 1290, 2), ("Amana", "ALXS5BA{t2}10", "R-32", 15.2, 1520, 1),
    ("Daikin", "DX4SEA{t2}10", "R-410A", 14.3, 1100, 2), ("Daikin", "DX5SEA{t2}10", "R-410A", 15.2, 1390, 1),
    ("Daikin", "DC4SEA{t2}10", "R-32", 14.3, 1310, 2), ("Daikin", "DC5SEA{t2}10", "R-32", 15.2, 1580, 1),
    ("Carrier", "24SCA5{t2}A003", "R-410A", 14.3, 1420, 2), ("Carrier", "24ABC6{t2}A003", "R-410A", 15.2, 1610, 3),
    ("Carrier", "24ANB7{t2}A003", "R-410A", 16.0, 2060, 1),
    ("Carrier", "26SCA4{t2}N003", "R-454B", 13.4, 1510, 2), ("Carrier", "26SCA5{t2}A003", "R-454B", 14.3, 1620, 3),
    ("Bryant", "114SAN{t3}00N", "R-410A", 13.4, 1290, 2), ("Bryant", "115SAN{t3}00W", "R-410A", 14.3, 1390, 2),
    ("Bryant", "134SAN{t3}00N", "R-454B", 13.4, 1450, 2), ("Bryant", "135SAN{t3}00W", "R-454B", 14.3, 1560, 3),
    ("Heil", "N4A4S{t2}AKANA", "R-410A", 14.3, 1130, 2),
    ("Heil", "N5A4S{t2}AKANA", "R-454B", 14.3, 1290, 3), ("Heil", "N5A5S{t2}AKANA", "R-454B", 15.2, 1480, 1),
    ("Trane", "4TTR4{t3}N1000A", "R-410A", 14.3, 1580, 3), ("Trane", "4TTR5{t3}N1000A", "R-410A", 15.2, 1790, 1),
    ("Trane", "5TTR4{t3}A1000A", "R-454B", 14.3, 1810, 3), ("Trane", "5TTR5{t3}A1000A", "R-454B", 15.2, 2070, 1),
    ("American Standard", "4A7A4{t3}N1000A", "R-410A", 14.3, 1560, 2),
    ("American Standard", "5A7A4{t3}A1000A", "R-454B", 14.3, 1790, 2),
    ("American Standard", "5A7A5{t3}A1000A", "R-454B", 15.2, 2040, 1),
    ("Rheem", "RA14AZ{t2}AJ1NA", "R-410A", 14.3, 1310, 3), ("Rheem", "RA16AZ{t2}AJ1NA", "R-410A", 16.0, 1690, 1),
    ("Rheem", "RA14AY{t2}AJ1NA", "R-454B", 14.3, 1510, 3), ("Rheem", "RA15AY{t2}AJ1NA", "R-454B", 15.2, 1720, 1),
    ("Lennox", "ML14XC1-{t3}-230A01", "R-410A", 14.3, 1430, 2), ("Lennox", "EL16XC1-{t3}-230A02", "R-410A", 16.0, 1840, 3),
    ("Lennox", "ML14KC1-{t3}-230A01", "R-454B", 14.3, 1640, 3), ("Lennox", "ML17XC1-{t3}-230A01", "R-454B", 16.2, 1960, 2),
    ("Lennox", "ML18XC1-{t3}-230A01", "R-454B", 17.2, 2230, 1),
    ("York", "YCE{t2}B21S", "R-410A", 14.3, 1190, 2),
    ("York", "YC4{t2}E2S11", "R-454B", 14.3, 1420, 3), ("York", "YC5{t2}E2S11", "R-454B", 15.2, 1630, 1),
]
HP_LINES = [
    ("Goodman", "GSZB40{t2}10", "R-410A", 14.3, 1330, 3), ("Goodman", "GSZH50{t2}10", "R-410A", 15.2, 1530, 1),
    ("Goodman", "GLZS4BA{t2}10", "R-32", 14.3, 1510, 3), ("Goodman", "GLZS5BA{t2}10", "R-32", 15.2, 1720, 1),
    ("Amana", "ASZB40{t2}10", "R-410A", 14.3, 1460, 2), ("Amana", "ALZS4BA{t2}10", "R-32", 14.3, 1660, 2),
    ("Daikin", "DZ4SEA{t2}10", "R-410A", 14.3, 1490, 2), ("Daikin", "DH4SEA{t2}10", "R-32", 14.3, 1690, 2),
    ("Daikin", "DH5SEA{t2}10", "R-32", 15.2, 1930, 1),
    ("Carrier", "25SCA5{t2}A003", "R-410A", 14.3, 1790, 2), ("Carrier", "25HCC5{t2}A003", "R-410A", 15.2, 1940, 3),
    ("Carrier", "25VNA8{t2}A003", "R-410A", 18.0, 3650, 0.5),
    ("Carrier", "27SCA5{t2}A003", "R-454B", 14.3, 2080, 3),
    ("Bryant", "215SAN{t3}00W", "R-410A", 14.3, 1740, 2), ("Bryant", "235SAN{t3}00W", "R-454B", 14.3, 1990, 2),
    ("Heil", "N4H4S{t2}AKANA", "R-410A", 14.3, 1440, 2), ("Heil", "N5H4S{t2}AKANA", "R-454B", 14.3, 1640, 2),
    ("Trane", "4TWR4{t3}N1000A", "R-410A", 14.3, 1930, 2), ("Trane", "4TWR7{t3}1000A", "R-410A", 16.0, 2480, 2),
    ("Trane", "4TWR8{t3}1000A", "R-454B", 16.0, 2770, 2), ("Trane", "5TWR4{t3}A1000A", "R-454B", 14.3, 2210, 3),
    ("American Standard", "4A6H4{t3}N1000A", "R-410A", 14.3, 1910, 2),
    ("American Standard", "5A6H4{t3}A1000A", "R-454B", 14.3, 2180, 2),
    ("Rheem", "RP14AZ{t2}AJ1NA", "R-410A", 14.3, 1640, 3), ("Rheem", "RP14AY{t2}AJ2NA", "R-454B", 14.3, 1880, 3),
    ("Rheem", "RP15AY{t2}AJ2NA", "R-454B", 15.2, 2110, 1),
    ("Lennox", "ML14XP1-{t3}-230A01", "R-410A", 14.3, 1800, 2), ("Lennox", "ML14KP1-{t3}-230A01", "R-454B", 14.3, 2070, 3),
    ("Lennox", "XP25-{t3}-230A08", "R-454B", 20.0, 4650, 0.5),
    ("York", "YHE{t2}B21S", "R-410A", 14.3, 1510, 2), ("York", "YH4{t2}E2S11", "R-454B", 14.3, 1730, 3),
]
# (brand, format, refrigerant, 3-ton cost, popularity)
AH_LINES = [
    ("Goodman", "AMST{t2}CU1400", "R-410A", 760, 3), ("Goodman", "AHVE{t2}CP1400", "R-410A", 980, 1),
    ("Goodman", "AMST{t2}CU1300", "R-32", 850, 3), ("Goodman", "AHVE{t2}CP1300", "R-32", 1090, 1),
    ("Amana", "AVPEC{t2}C14", "R-410A", 1080, 2), ("Amana", "AVPEC{t2}C13", "R-32", 1200, 2),
    ("Daikin", "DFVE{t2}CP1400", "R-410A", 1050, 2), ("Daikin", "DFVE{t2}CP1300", "R-32", 1180, 2),
    ("Carrier", "FB4CNP{t3}L00", "R-410A", 940, 3), ("Carrier", "FJ5ANXB{t2}L00", "R-454B", 1080, 3),
    ("Bryant", "FB4CNF{t3}L00", "R-410A", 920, 2), ("Bryant", "FJ5ANXC{t2}L00", "R-454B", 1060, 2),
    ("Heil", "FEM4X{t2}00AL", "R-410A", 780, 2), ("Heil", "FEM5X{t2}00AL", "R-454B", 900, 2),
    ("Trane", "TEM4B0C{t2}M31SA", "R-410A", 1010, 3), ("Trane", "5TEM4D{t2}AC31SA", "R-454B", 1160, 3),
    ("American Standard", "TEM6A0C{t2}H31SA", "R-410A", 1070, 2), ("American Standard", "5TEM6D{t2}AC31SA", "R-454B", 1210, 2),
    ("Rheem", "RH1TZ{t2}17STANNJ", "R-410A", 870, 3), ("Rheem", "RH2TY{t2}17STANNJ", "R-454B", 1010, 3),
    ("Lennox", "CBA25UH-{t3}-230", "R-410A", 960, 3), ("Lennox", "CBK45UHPT-{t3}-230", "R-454B", 1110, 3),
    ("York", "JHET{t2}CBD2SN1", "R-410A", 820, 2), ("York", "JMET{t2}CCE2SN1", "R-454B", 930, 3),
]
COIL_LINES = [
    ("Goodman", "CAPTA{t2}{h}{c}4", "R-410A", 430, 3), ("Goodman", "CHPTA{t2}{h}{c}4", "R-410A", 450, 1),
    ("Goodman", "CAPTA{t2}{h}{c}3", "R-32", 490, 3), ("Goodman", "CHPTA{t2}{h}{c}3", "R-32", 510, 1),
    ("Amana", "CAPEA{t2}{h}{c}4", "R-410A", 480, 2), ("Amana", "CAPEA{t2}{h}{c}3", "R-32", 540, 2),
    ("Daikin", "CAPDA{t2}{h}{c}4", "R-410A", 480, 2), ("Daikin", "CAPDA{t2}{h}{c}3", "R-32", 540, 2),
    ("Carrier", "CVPVA{t2}{w}XMA", "R-410A", 620, 2), ("Carrier", "CAPMP{t2}{w}AMA", "R-410A", 560, 2),
    ("Carrier", "CVAVA{t2}{w}XMA", "R-454B", 720, 2), ("Carrier", "CAAMP{t2}{w}AMA", "R-454B", 650, 2),
    ("Bryant", "CNPVP{t2}{w}ALA", "R-410A", 570, 2), ("Bryant", "CAAVP{t2}{w}ALA", "R-454B", 660, 2),
    ("Heil", "END4X{t2}B{w}A", "R-410A", 470, 2), ("Heil", "END5X{t2}B{w}A", "R-454B", 550, 2),
    ("Trane", "4TXCB{t3}DS3HCA{w}", "R-410A", 690, 2), ("Trane", "5TXCB{t3}DS3HCA{w}", "R-454B", 800, 2),
    ("American Standard", "4MXCB{t3}DS3HCA{w}", "R-410A", 680, 2), ("American Standard", "5MXCB{t3}DS3HCA{w}", "R-454B", 790, 2),
    ("Rheem", "RCF{t2}{w}STAMCA", "R-410A", 540, 2), ("Rheem", "RCFY{t2}{w}STAMCA", "R-454B", 630, 2),
    ("Lennox", "CX35-{t2}{c}-6F", "R-410A", 610, 2), ("Lennox", "CK40CT-{t2}{c}-6F", "R-454B", 710, 2),
    ("York", "CM{t2}{c}XHS1", "R-410A", 500, 2), ("York", "CMY{t2}{c}XHS1", "R-454B", 580, 2),
    ("Aspen", "CE{t2}A44-{w}5", "R-410A", 420, 1), ("Aspen", "CEY{t2}A44-{w}5", "R-454B", 480, 1),
    ("ADP", "HE{t2}8{w}D145", "R-410A", 410, 1), ("ADP", "HEY{t2}8{w}D145", "R-454B", 470, 1),
]
# (brand, format, AFUE, 80 MBH cost, popularity)
FURNACE_LINES = [
    ("Goodman", "GR9S80{m}{f}{c}N", 80, 800, 3), ("Goodman", "GM9S96{m}{f}{c}N", 96, 990, 3),
    ("Goodman", "GM9C96{m}{f}{c}N", 96, 1230, 1), ("Amana", "AR9S80{m}{f}{c}N", 80, 850, 1),
    ("Amana", "AM9S96{m}{f}{c}N", 96, 1090, 2), ("Daikin", "DM80SS{m}{f}{c}N", 80, 850, 1),
    ("Daikin", "DM96SE{m}{f}{c}N", 96, 1120, 2),
    ("Carrier", "58SC0B{m}E{w}--{f}", 80, 960, 2), ("Carrier", "59SC5B{m}E{w}--{f}", 95, 1240, 3),
    ("Carrier", "59TP6C{m}V{w}--{f}", 96, 1660, 1), ("Bryant", "810SB{m}E{w}{f}A", 80, 940, 2),
    ("Bryant", "912SB{m}E{w}{f}A", 95, 1210, 2), ("Heil", "N80ESN{m}{w}{f}A", 80, 810, 2),
    ("Heil", "N96MSN{m}{w}{f}A", 96, 1050, 2), ("Trane", "S8X1B{m}M{f}PSA", 80, 1020, 2),
    ("Trane", "S9X1B{m}U{f}PSA", 96, 1330, 3), ("Trane", "S9V2B{m}U{f}VSA", 96, 1720, 1),
    ("American Standard", "S8B1B{m}M{f}PSA", 80, 1010, 1), ("American Standard", "S9B1B{m}U{f}PSA", 96, 1320, 2),
    ("Rheem", "R801T{m}4{c}{w}M4SNAS", 80, 830, 3), ("Rheem", "R951T{m}5{c}{w}M4SNAS", 95, 1080, 3),
    ("Lennox", "ML180UH{m}E{f}{c}", 80, 940, 2), ("Lennox", "ML196UH{m}XE{f}{c}", 96, 1260, 3),
    ("Lennox", "EL296UH{m}XV{f}{c}", 96, 1690, 1), ("York", "TG8S{m}{c}{f}MP11", 80, 800, 2),
    ("York", "TM9E{m}{c}{f}MP11", 96, 1040, 3),
]
FURNACE_SIZES = [("040", "03", "A", "14", 0.86, 1), ("060", "03", "B", "17", 0.93, 3), ("080", "03", "B", "17", 0.98, 3),
                 ("080", "04", "C", "21", 1.0, 3), ("100", "04", "C", "21", 1.09, 2), ("100", "05", "C", "21", 1.12, 1),
                 ("120", "05", "D", "24", 1.23, 0.7)]
# Residential package units: (brand, format, refrigerant, kind, 3-ton cost, popularity)
PKG_LINES = [
    ("Goodman", "GPCH3{t2}41", "R-410A", "AC", 1990, 2), ("Goodman", "GPCH3{t2}31", "R-32", "AC", 2210, 3),
    ("Goodman", "GPHH3{t2}41", "R-410A", "Heat Pump", 2280, 3), ("Goodman", "GPHH3{t2}31", "R-32", "Heat Pump", 2520, 3),
    ("Goodman", "GPGM3{t2}08041", "R-410A", "Gas/Electric", 2560, 3), ("Goodman", "GPGM3{t2}08031", "R-32", "Gas/Electric", 2860, 3),
    ("Carrier", "38MGRQ{t2}D3", "R-410A", "Heat Pump", 2790, 2),
    ("Carrier", "48VGNA{t2}0903", "R-410A", "Gas/Electric", 3120, 2), ("Carrier", "48VGPA{t2}0903", "R-454B", "Gas/Electric", 3560, 2),
    ("Rheem", "RGEA14{t2}AJT08", "R-410A", "Gas/Electric", 2720, 2), ("Rheem", "RGEAY14{t2}AJT08", "R-454B", "Gas/Electric", 3090, 2),
    ("Trane", "4TCY4{t3}A1000A", "R-410A", "AC", 2690, 1), ("Trane", "5TCY4{t3}A1000A", "R-454B", "AC", 3060, 1),
    ("York", "PCG4B{t2}0752X1", "R-410A", "Gas/Electric", 2540, 1), ("York", "PCG4E{t2}0752X1", "R-454B", "Gas/Electric", 2890, 1),
]
RTU_TONS = {3: 0.55, 4: 0.60, 5: 0.66, 6: 0.80, 7.5: 1.0, 8.5: 1.10, 10: 1.25, 12.5: 1.55, 15: 1.95, 20: 2.5, 25: 3.0}
RTU_LINES = [
    ("Daikin", "DFC{t3}0{v}D00001S", "R-410A", "Cooling", 7300, 2), ("Daikin", "DSC{t3}0{v}D00001S", "R-32", "Cooling", 8200, 2),
    ("Daikin", "DFG{t3}0{v}DL0001S", "R-410A", "Gas/Electric", 8000, 2), ("Daikin", "DSG{t3}0{v}DL0001S", "R-32", "Gas/Electric", 8900, 3),
    ("Carrier", "48FCE{n}A2A{v}", "R-410A", "Gas/Electric", 9100, 3), ("Carrier", "50FCQ{n}A2A{v}", "R-410A", "Heat Pump", 9300, 1),
    ("Carrier", "48FED{n}A2A{v}", "R-454B", "Gas/Electric", 10300, 3), ("Carrier", "50FEQ{n}A2A{v}", "R-454B", "Heat Pump", 10500, 1),
    ("Trane", "TSC{t3}G{v}S0000", "R-410A", "Cooling", 9000, 2), ("Trane", "YSC{t3}G{v}S0000", "R-410A", "Gas/Electric", 9600, 2),
    ("Trane", "TSK{t3}A{v}S000000", "R-454B", "Cooling", 10200, 2), ("Trane", "YSK{t3}A{v}S000000", "R-454B", "Gas/Electric", 10900, 3),
    ("Lennox", "LGH{t3}H4E{v}Y", "R-410A", "Gas/Electric", 9300, 2), ("Lennox", "LGT{t3}H4E{v}Y", "R-454B", "Gas/Electric", 10600, 2),
    ("York", "ZE{t3}H12A{v}", "R-410A", "Gas/Electric", 8300, 1), ("York", "ZEY{t3}H12A{v}", "R-454B", "Gas/Electric", 9500, 1),
]
# (brand, format, refrigerant, tier, 12k system cost, popularity, end of production)
MINI_LINES = [
    ("Mitsubishi", "MUZ-WX{k}NL", "R-454B", "18 SEER2", 1080, 3, None), ("Mitsubishi", "MUZ-GX{k}NL", "R-454B", "25.6 SEER2", 1560, 3, None),
    ("Mitsubishi", "MUZ-GS{k}NA", "R-410A", "25.6 SEER2", 1340, 3, 1), ("Mitsubishi", "MUZ-FS{k}NA", "R-410A", "26.3 SEER2", 1700, 2, 1),
    ("Daikin", "RXC{k}AXVJU", "R-32", "18 SEER2", 860, 3, None), ("Daikin", "RXL{k}AXVJU", "R-32", "20 SEER2", 1240, 2, None),
    ("LG", "LS{k}0HEV2", "R-410A", "19 SEER2", 700, 2, 1), ("LG", "KUSXB{k}1A", "R-32", "16.4 SEER2", 880, 2, None),
    ("Gree", "LIV{k}HP230V1R32AO", "R-32", "19 SEER2", 810, 2, None), ("Gree", "SAP{k}HP230V1AO", "R-410A", "24 SEER2", 980, 1, 1),
    ("MrCool", "DIY-{k}-HP-WM-230D25-O", "R-454B", "22 SEER2", 1390, 2, None),
    ("Fujitsu", "AOUG{k}LZAH1", "R-410A", "23 SEER2", 1420, 2, 1), ("Fujitsu", "AOUH{k}KWAS1", "R-32", "18 SEER2", 1130, 2, None),
]

# OEM replacement parts: per-brand number format for each part family.
# "{n}" is a serial; "{a}"/"{b}" are letters.
OEM_FORMATS = {
    "Goodman": {"Board": "PCBBF{n3}S", "Motor": "0131M{n5}S", "Valve": "0151M{n5}S", "Switch": "0130F{n5}S", "Other": "B{n7}S"},
    "Amana": {"Board": "PCBKF{n3}S", "Motor": "D{n7}S", "Valve": "0151F{n5}P", "Switch": "0130M{n5}P", "Other": "R{n7}"},
    "Daikin": {"Board": "PCBJA{n3}", "Motor": "0131F{n5}", "Valve": "0151B{n5}", "Switch": "0130B{n5}", "Other": "RSKP{n4}"},
    "Carrier": {"Board": "HK42FZ{n3}", "Motor": "HC{n2}{a}{b}{n3}", "Valve": "EF{n2}CW{n3}", "Switch": "HK06{a}{b}{n3}", "Other": "LH33{a}{b}{n3}"},
    "Bryant": {"Board": "CEPL13{n4}", "Motor": "HD{n2}{a}{b}{n3}", "Valve": "EF33CZ{n3}", "Switch": "HH18HA{n3}", "Other": "325{n3}-{n3}"},
    "Heil": {"Board": "117{n4}", "Motor": "101{n4}", "Valve": "100{n4}", "Switch": "101{n4}A", "Other": "134{n4}"},
    "Trane": {"Board": "CNT0{n4}", "Motor": "MOT{n5}", "Valve": "VAL{n5}", "Switch": "SWT0{n4}", "Other": "KIT{n5}"},
    "American Standard": {"Board": "BRD0{n4}", "Motor": "MOT{n5}", "Valve": "VAL{n5}", "Switch": "SWT{n5}", "Other": "PNL{n5}"},
    "Rheem": {"Board": "62-{n5}-{n2}", "Motor": "51-{n5}-{n2}", "Valve": "60-{n5}-{n2}", "Switch": "47-{n5}-{n2}", "Other": "AS-{n5}-{n2}"},
    "Lennox": {"Board": "{n6}-01", "Motor": "{n2}W{n2}", "Valve": "{n2}L{n2}", "Switch": "{n2}M{n2}", "Other": "{n2}K{n2}"},
    "York": {"Board": "S1-331{n8}", "Motor": "S1-024{n8}", "Valve": "S1-025{n8}", "Switch": "S1-026{n8}", "Other": "S1-373{n8}"},
}
# (category, sub_type, number family, cost, popularity, numbers per brand)
OEM_PARTS = [
    ("ControlBoard", "Furnace IFC", "Board", 92, 6, 24), ("ControlBoard", "Defrost Board", "Board", 61, 4, 12),
    ("ControlBoard", "Air Handler Board", "Board", 54, 3, 12), ("ControlBoard", "A2L Mitigation Board", "Board", 64, 2, 6),
    ("Motor", "Condenser Fan", "Motor", 92, 6, 28), ("Motor", "Blower", "Motor", 88, 4, 20),
    ("Motor", "ECM Blower", "Motor", 265, 4, 20), ("Motor", "Inducer", "Motor", 118, 5, 22),
    ("GasIgnition", "Gas Valve", "Valve", 78, 4, 16), ("GasIgnition", "Hot Surface Igniter", "Other", 19, 8, 10),
    ("GasIgnition", "Flame Sensor", "Other", 9.5, 8, 6), ("GasIgnition", "Pressure Switch", "Switch", 24, 6, 24),
    ("GasIgnition", "Limit Switch", "Switch", 14, 4, 20), ("ServicePart", "Heat Exchanger", "Other", 285, 1, 12),
    ("ServicePart", "TXV", "Valve", 59, 5, 20), ("ServicePart", "Reversing Valve", "Valve", 68, 2, 12),
    ("ServicePart", "Fan Blade", "Other", 33, 2, 16), ("ServicePart", "Blower Wheel", "Other", 54, 2, 14),
    ("ServicePart", "Drain Pan", "Other", 41, 2, 10), ("ServicePart", "Temperature Sensor", "Switch", 17, 3, 14),
    ("ServicePart", "Transformer", "Other", 18, 3, 6), ("Capacitor", "OEM Run", "Other", 10.5, 5, 16),
    ("Contactor", "OEM", "Switch", 17, 4, 8), ("Coil", "Condenser", "Other", 510, 0.6, 14),
]

REFRIGERANTS = {  # gas: (cylinder lb, cost per standard cylinder today)
    "R-410A": (25, 148), "R-454B": (20, 280), "R-32": (20, 150), "R-22": (30, 610), "R-134a": (30, 225),
    "R-404A": (24, 218), "R-407C": (25, 218), "R-448A": (25, 238), "R-449A": (25, 204), "R-1234yf": (10, 259),
}


def _slug(part: str) -> str:
    return re.sub(r"[^A-Z0-9]+", "-", part.upper()).strip("-")


def _mfr_code(mfr: str) -> str:
    special = {"American Standard": "AMS", "US Motors": "USM", "White-Rodgers": "WHR", "Hart & Cooley": "HRT",
               "Johnson Controls": "JCI", "Johns Manville": "JMV", "Yellow Jacket": "YJK", "Charlotte Pipe": "CPF",
               "Carrier": "CAR", "American": "AMR", "Marathon": "MTN", "MARS": "MAR", "Square D": "SQD", "Emerson": "EMR",
               "Fresh-Aire": "FAV", "Heil": "HEI", "Honeywell": "HON", "Royal Metal": "RMP", "A-Gas": "AGS"}
    return special.get(mfr) or re.sub(r"[^A-Z]", "", mfr.upper())[:3]


TAGS = {
    "Capacitor": "CAP", "Contactor": "CON", "Motor": "MTR", "Refrigerant": "RFG", "Coil": "COL",
    "ControlBoard": "CTL", "Thermostat": "TST", "AirConditioner": "ACU", "HeatPump": "HPU", "AirHandler": "AHU",
    "Furnace": "FUR", "PackageUnit": "PKG", "MiniSplit": "MSP", "Compressor": "CMP", "GasIgnition": "GAS",
    "ServicePart": "SVC", "Refrigeration": "REF", "Copper": "COP", "Electrical": "ELE", "Ductwork": "DCT",
    "Grille": "GRL", "Filter": "FLT", "IAQ": "IAQ", "Chemical": "CHM", "Tool": "TOL", "Supply": "SUP",
}
EQUIPMENT = {"AirConditioner", "HeatPump", "AirHandler", "Furnace", "PackageUnit", "MiniSplit"}


class _Catalog:
    def __init__(self, rng: np.random.Generator) -> None:
        self.rng = rng
        self.rows: dict[str, dict] = {}

    def add(self, category: str, sub_type: str, mfr: str, part: str, name: str, cost: float, pop: float,
            refrigerant: str | None = None, tons: float | None = None, launch: date | None = None,
            discontinued: bool = False, known: bool = False) -> None:
        """Add one product. ``known`` marks a real published number: it keeps its
        full popularity, so the best sellers are recognisable parts."""
        sku_id = f"{TAGS[category]}-{_mfr_code(mfr)}-{_slug(part)}"
        if sku_id in self.rows:
            return
        cost *= 1.0 if known else self.rng.uniform(0.94, 1.06)
        gm = GM_GAS if category == "Refrigerant" else GM_EQUIP if category in EQUIPMENT else GM_PARTS.get(category, GM_PART)
        # Long-tail demand: a few numbers in each family sell most of the units.
        pop *= 3.0 if known else self.rng.lognormal(-0.6, 1.1)
        self.rows[sku_id] = {
            "id": sku_id, "name": f"{mfr} {name}", "category": category, "sub_type": sub_type,
            "manufacturer": mfr, "mfr_part_number": part, "unit_cost": round(cost, 2),
            "list_price": round(cost / (1 - gm), 2), "refrigerant": refrigerant, "capacity_tons": tons,
            "status": "Discontinued" if discontinued else "Active", "launch": launch, "pop": pop,
        }


def _equipment(c: _Catalog) -> None:
    def era(gas: str) -> dict:
        return {"discontinued": True} if gas == "R-410A" else {"launch": A2L_LAUNCH}

    for lines, category, kind in ((AC_LINES, "AirConditioner", "Split AC"), (HP_LINES, "HeatPump", "Split Heat Pump")):
        for (mfr, fmt, gas, seer, cost, pop), t in product(lines, SIZES):
            launch = date(2024, 7, 1) if fmt.startswith("4TWR8") else era(gas).get("launch")
            c.add(category, kind, mfr, fmt.format(t2=t, t3=f"{t:03d}"),
                  f"{t / 12:g} Ton {seer:g} SEER2 {kind} Condenser {gas}", cost * SIZE_COST[t], pop, gas, t / 12,
                  launch=launch, discontinued=gas == "R-410A", known=t == 36)
    for (mfr, fmt, gas, cost, pop), t in product(AH_LINES, SIZES):
        c.add("AirHandler", "Air Handler", mfr, fmt.format(t2=t, t3=f"{t:03d}"), f"{t / 12:g} Ton Air Handler {gas}",
              cost * SIZE_COST[t], pop, gas, t / 12, **era(gas))
    for (mfr, fmt, gas, cost, pop), t, (cab, w, h) in product(
            COIL_LINES, SIZES, (("B", "17", "22"), ("C", "21", "26"), ("D", "24", "30"))):
        c.add("Coil", "Evaporator", mfr, fmt.format(t2=t, t3=f"{t:03d}", c=cab, w=w, h=h),
              f'{t / 12:g} Ton {w}" Cased Evaporator Coil {gas}', cost * SIZE_COST[t] * (0.96 + int(w) / 500), pop, gas, t / 12, **era(gas))
    for (mfr, fmt, afue, cost, pop), (mbh, cfm, cab, w, k, sp) in product(FURNACE_LINES, FURNACE_SIZES):
        c.add("Furnace", "80% AFUE" if afue == 80 else "95%+ AFUE", mfr, fmt.format(m=mbh, f=cfm, c=cab, w=w),
              f"{int(mbh)}K BTU {afue}% AFUE Gas Furnace", cost * k, pop * sp)
    for (mfr, fmt, gas, kind, cost, pop), t in product(PKG_LINES, [24, 30, 36, 42, 48, 60]):
        c.add("PackageUnit", "Residential Package", mfr, fmt.format(t2=t, t3=f"{t:03d}"), f"{t / 12:g} Ton Package {kind} {gas}",
              cost * SIZE_COST[t], pop, gas, t / 12, **era(gas))
    for (mfr, fmt, gas, kind, cost, pop), (tons, k), v in product(RTU_LINES, RTU_TONS.items(), ("3", "4")):
        volts = {"3": "208/230-3", "4": "460-3"}[v]
        c.add("PackageUnit", "Light Commercial RTU", mfr, fmt.format(t3=f"{int(tons * 12):03d}", n=f"{int(tons + 1):02d}", v=v),
              f"{tons:g} Ton Rooftop {kind} {volts} {gas}", cost * k, pop * (1 if v == "3" else 0.6) * (1.4 if tons <= 10 else 0.6),
              gas, tons, **era(gas))
    for (mfr, fmt, gas, tier, cost, pop, end), (k, m, sp) in product(
            MINI_LINES, ((9, 0.93, 2), (12, 1.0, 3), (18, 1.45, 2), (24, 1.75, 1.5), (30, 2.1, 0.6), (36, 2.4, 0.7))):
        c.add("MiniSplit", "Single-Zone" if k < 30 else "Multi-Zone", mfr, fmt.format(k=f"{k:02d}"),
              f"{k}K BTU {tier} Mini-Split Heat Pump System {gas}", cost * m, pop * sp, gas, k / 12,
              launch=A2L_LAUNCH if gas == "R-454B" else None, discontinued=bool(end))


def _oem_parts(c: _Catalog) -> None:
    letters = "ABCDEGHKQRZ"
    for mfr, formats in OEM_FORMATS.items():
        for category, sub, family, cost, pop, count in OEM_PARTS:
            tons_gas = category in ("Coil",) or sub == "TXV"
            for i in range(count):
                part = re.sub(r"\{n(\d)\}", lambda m: f"{c.rng.integers(10 ** int(m[1])):0{m[1]}d}", formats[family])
                part = part.replace("{a}", c.rng.choice(list(letters))).replace("{b}", c.rng.choice(list(letters)))
                gas = None
                if tons_gas:
                    a2l = "R-32" if mfr in ("Goodman", "Amana", "Daikin") else "R-454B"
                    gas = str(c.rng.choice(["R-410A", "R-22", a2l], p=[0.7, 0.12, 0.18]))
                elif sub == "A2L Mitigation Board":
                    gas = "R-32" if mfr in ("Goodman", "Amana", "Daikin") else "R-454B"
                label = f"OEM {sub}" if sub != "OEM Run" else "OEM Run Capacitor"
                label = "OEM Contactor" if category == "Contactor" else label
                if category == "Motor":
                    label += f" Motor {c.rng.choice(['1/6', '1/4', '1/3', '1/2', '3/4'])} HP"
                elif category == "Coil":
                    label += " Coil"
                c.add(category, sub, mfr, part, f"{label}{f' {gas}' if gas else ''}", cost * c.rng.uniform(0.7, 1.45),
                      pop * BRAND_SHARE[mfr] * 6, gas, launch=A2L_LAUNCH if gas in ("R-454B", "R-32") else None)
    # Real published replacement numbers, and those the hand-authored documents name.
    for row in [
        ("Motor", "Condenser Fan", "Carrier", "HC39GE237", "OEM Condenser Fan Motor 1/4 HP", 128, 9),
        ("Capacitor", "OEM Run", "Carrier", "P291-5054R", "OEM Run Capacitor 5 MFD 440V", 8.4, 8),
        ("ServicePart", "Fan Blade", "Carrier", "LA01EB203", "OEM Condenser Fan Blade", 41, 3),
        ("Motor", "Inducer", "Carrier", "HC27CB119", "OEM Inducer Motor", 172, 4),
        ("GasIgnition", "Flame Sensor", "Carrier", "LH680013", "OEM Flame Sensor", 14.5, 8),
        ("Motor", "Inducer", "Goodman", "B1859005S", "OEM Inducer Motor", 96, 8),
        ("ControlBoard", "Furnace IFC", "Goodman", "PCBBF132S", "OEM Two-Stage Furnace Control Board", 58, 8),
        ("Motor", "ECM Blower", "Goodman", "0131M00182", "OEM ECM End Bell 1/2 HP", 162, 5),
        ("Motor", "ECM Blower", "Goodman", "0131M00183", "OEM ECM End Bell 3/4 HP", 174, 4),
        ("Motor", "ECM Blower", "Goodman", "0131M00184", "OEM ECM End Bell 1 HP", 181, 4),
        ("Motor", "Inducer", "Rheem", "70-24157-03", "OEM Inducer Motor with Gasket", 188, 6),
        ("ControlBoard", "Furnace IFC", "Trane", "CNT03076", "OEM Furnace Control Board", 88, 6),
        ("ControlBoard", "Furnace IFC", "Lennox", "Y7761", "OEM Furnace Control Board (replaces 83M00)", 148, 6),
        ("ControlBoard", "A2L Mitigation Board", "Lennox", "508426-01", "OEM R-454B Refrigerant Detection Board", 71, 3),
    ]:
        gas = "R-454B" if row[1] == "A2L Mitigation Board" else None
        c.add(*row, refrigerant=gas, launch=A2L_LAUNCH if gas else None, known=True)


def _aftermarket(c: _Catalog) -> None:
    # Capacitors
    singles = [3, 4, 5, 7.5, 10, 12.5, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 70, 80]
    duals = [(m, f) for m in (15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 70, 80) for f in (3, 4, 5, 7.5, 10)]
    hot = {(35, 5): 8, (45, 5): 9, (40, 5): 6, (30, 5): 4, (50, 5): 4, (55, 5): 4, (60, 5): 3, (25, 5): 2}
    known = {("Packard", 35, 5, 440, "Round"): "TRCFD355", ("Genteq", 35, 5, 440, "Round"): "97F9848",
             ("MARS", 35, 5, 440, "Round"): "14283", ("MARS", 45, 5, 440, "Round"): "14288", ("MARS", 35, 5, 370, "Oval"): "14072"}
    serial = {"Genteq": 9601, "MARS": 12101}
    for mfr, k, share in (("Packard", 1.0, 3), ("Genteq", 1.35, 2), ("MARS", 1.15, 3)):
        for (m, f), volts, shape in product([(s, 0) for s in singles] + duals, (440, 370), ("Round", "Oval")):
            code = f"{m:g}".replace(".", "") + (f"{f:g}".replace(".", "") if f else "")
            serial[mfr] = serial.get(mfr, 0) + 1
            part = known.get((mfr, m, f, volts, shape)) or {
                "Packard": f"{'TRCF' if shape == 'Round' else 'TOCF'}{'D' if f else ''}{code}{'' if volts == 440 else 'A'}",
                "Genteq": f"97F{serial['Genteq']}", "MARS": str(serial["MARS"])}[mfr]
            pop = share * (hot.get((m, f), 0.35) if f else (1.6 if m in (5, 7.5, 10) else 0.4))
            pop *= (1.0 if volts == 440 else 0.2) * (1.0 if shape == "Round" else 0.4)
            c.add("Capacitor", "Dual-Run" if f else "Run", mfr, part,
                  f"{m:g}{f'+{f:g}' if f else ''} MFD {volts}V {shape} {'Dual ' if f else ''}Run Capacitor",
                  (3.1 + 0.11 * m + 0.25 * f) * k, pop, known=(mfr, m, f, volts, shape) in known)
    for lo in (21, 43, 64, 88, 108, 124, 145, 161, 189, 216, 233, 270, 324, 400):
        for mfr, volts in product(("MARS", "Packard"), (125, 250, 330)):
            c.add("Capacitor", "Start", mfr, f"{'PMJ' if mfr == 'Packard' else 'SC'}{lo}-{volts}", f"{lo}-{int(lo * 1.2)} MFD {volts}V Start Capacitor", 6.5 + lo / 60, 0.4)
    c.add("Capacitor", "Run", "AmRad", "12200", "Turbo 200 Universal Run Capacitor 2.5-67.5 MFD", 44, 3, known=True)
    for part, desc, cost, pop in (("SPP6", "Hard Start Kit 1/2-10 HP PTC", 8.5, 7), ("SPP5", "Hard Start Kit 1/2-3 HP PTC", 7.1, 3),
                                  ("SPP7S", "Hard Start Kit 4-10 HP", 12, 2), ("SPP8E", "Electronic Hard Start Kit 3-5 Ton", 19, 2)):
        c.add("Capacitor", "Hard-Start", "Supco", part, desc, cost, pop, known=True)
    for part, desc, cost in (("CSRU1", "5-2-1 Compressor Saver 1-3 Ton", 25, ), ("CSRU2", "5-2-1 Compressor Saver 3.5-5 Ton", 27), ("CSRU3", "5-2-1 Compressor Saver 4-5 Ton", 31)):
        c.add("Capacitor", "Hard-Start", "MARS", part, desc, cost, 4, known=True)

    # Contactors
    coils = {"24V": ("A", "A5013", "T"), "120V": ("B", "B5002", "A"), "240V": ("C", "C5011", "B")}
    for poles, amps, coil in product((1, 2, 3), (20, 25, 30, 40, 50, 60, 75, 90), coils):
        pop = {1: 3, 2: 4, 3: 1}[poles] * {30: 3, 40: 2}.get(amps, 0.4) * (1 if coil == "24V" else 0.12)
        desc = f"{poles}-Pole {amps}A {coil} Coil Contactor"
        cost = 5.6 + amps * 0.12 + poles * 2.1 + (amps > 50) * 22
        p, h, e = coils[coil]
        real = coil == "24V" and amps == 30 and poles == 2
        c.add("Contactor", f"{poles}-Pole", "Packard", f"C{poles}{amps}{p}", desc, cost, pop * 1.6, known=real)
        c.add("Contactor", f"{poles}-Pole", "Honeywell", f"DP{poles}0{amps}{h}", desc, cost * 1.4, pop, known=real)
        c.add("Contactor", f"{poles}-Pole", "Eaton", f"C25{'ABD'[poles - 1]}N{'BCF'[poles - 1]}{poles}{amps}{e}", desc, cost * 1.5, pop * 0.7)
        c.add("Contactor", f"{poles}-Pole", "Siemens", f"45{poles}{amps}{p}G", desc, cost * 1.45, pop * 0.5)
        c.add("Contactor", f"{poles}-Pole", "MARS", f"{61000 + poles * 100 + amps + {'24V': 300, '120V': 500, '240V': 700}[coil]}", desc, cost * 1.1, pop * 0.7)
    c.add("Contactor", "2-Pole", "MARS", "91321", "2-Pole 30A 24V Coil Contactor", 11.4, 8, known=True)

    # Motors
    hps = {"1/8": 62, "1/6": 68, "1/5": 72, "1/4": 78, "1/3": 88, "1/2": 104, "3/4": 136, "1": 168}
    for mfr, prefix, k in (("US Motors", "K05", 1.0), ("Century", "FSE", 1.05), ("Genteq", "3S0", 1.0), ("Fasco", "D7", 0.97), ("Marathon", "X4", 1.1), ("Packard", "4", 0.85), ("MARS", "10", 0.9)):
        n = 100
        for (hp, cost), rpm, volts in product(hps.items(), (825, 1075, 1625), ("208-230V", "460V", "115V")):
            n += 7
            pop = {"1/4": 3, "1/3": 2.4, "1/6": 1.6, "1/2": 1.2}.get(hp, 0.4) * (1 if rpm == 1075 else 0.4) * (1 if volts == "208-230V" else 0.12)
            c.add("Motor", "Condenser Fan", mfr, f"{prefix}{n}", f"{hp} HP {rpm} RPM {volts} Condenser Fan Motor", cost * k * (1.25 if volts == "460V" else 1), pop)
            if rpm == 1075:
                c.add("Motor", "Blower", mfr, f"{prefix}{n}B", f"{hp} HP {rpm} RPM {volts} PSC Blower Motor", cost * k * 1.05, pop * 0.6)
    for args in [
        ("Condenser Fan", "US Motors", "5461", "Rescue 1/6-1/2 HP 1075 RPM Multi-HP Condenser Fan Motor", 88, 8),
        ("Condenser Fan", "Century", "FSE1026SV1", "1/4 HP 1075 RPM 208-230V Condenser Fan Motor", 74, 7),
        ("ECM Blower", "Genteq", "6105E", "Evergreen EM 1/2 HP 115V ECM Blower Motor", 168, 6),
        ("ECM Blower", "Genteq", "6107E", "Evergreen EM 3/4 HP 115V ECM Blower Motor", 184, 5),
        ("ECM Blower", "Genteq", "6110E", "Evergreen EM 1 HP 115V ECM Blower Motor", 199, 4),
        ("ECM Blower", "Genteq", "6205E", "Evergreen EM 1/2 HP 230V ECM Blower Motor", 176, 6),
        ("ECM Blower", "Genteq", "6207E", "Evergreen EM 3/4 HP 230V ECM Blower Motor", 190, 5),
        ("ECM Blower", "Genteq", "6210E", "Evergreen EM 1 HP 230V ECM Blower Motor", 208, 4),
        ("Inducer", "Fasco", "A163", "Universal Draft Inducer 115V", 82, 5),
    ]:
        c.add("Motor", *args, known=True)

    # Boards, ignition, gas valves
    for category, sub, mfr, part, desc, cost, pop in [
        ("ControlBoard", "Furnace IFC", "White-Rodgers", "50A55-843", "Universal Furnace Control Board", 79, 7),
        ("ControlBoard", "Furnace IFC", "White-Rodgers", "50M56U-843", "Universal Two-Stage Furnace Control Board", 121, 5),
        ("ControlBoard", "Furnace IFC", "Honeywell", "S9200U1000", "Universal Hot Surface Ignition Furnace Control", 98, 5),
        ("ControlBoard", "Ignition Module", "Honeywell", "S8610U3009", "Universal Intermittent Pilot Module", 86, 4),
        ("ControlBoard", "Ignition Module", "White-Rodgers", "50E47-843", "Universal HSI Module", 81, 2),
        ("ControlBoard", "Furnace IFC", "ICM", "ICM282A", "Furnace Control Board (replaces HK42FZ series)", 76, 6),
        ("ControlBoard", "Furnace IFC", "ICM", "ICM2813", "Furnace Control Board (replaces Lennox 83M00)", 84, 5),
        ("GasIgnition", "Hot Surface Igniter", "White-Rodgers", "21D64-2", "Universal Silicon Nitride Igniter Kit", 17, 10),
        ("GasIgnition", "Hot Surface Igniter", "White-Rodgers", "767A-372", "Silicon Carbide Igniter", 12, 6),
        ("GasIgnition", "Gas Valve", "Honeywell", "VR8205A2024", 'Direct Ignition Gas Valve 24V 1/2"', 108, 5),
        ("GasIgnition", "Gas Valve", "White-Rodgers", "36J22-214", "Fast-Open Gas Valve 140K BTU", 58, 6),
        ("GasIgnition", "Gas Valve", "White-Rodgers", "36J24-214", "Slow-Open Gas Valve 140K BTU", 60, 4),
    ]:
        c.add(category, sub, mfr, part, desc, cost, pop, known=True)
    for i in range(300, 360):
        c.add("ControlBoard", "Defrost Board" if i % 3 else "Furnace IFC", "ICM", f"ICM{i}", f"{'Defrost Control' if i % 3 else 'Furnace Control'} Board", 38 + i % 17 * 3, 0.8)
    for i in range(40):
        c.add("GasIgnition", ("Hot Surface Igniter", "Flame Sensor", "Pressure Switch", "Limit Switch")[i % 4], "Packard",
              f"{('IG', 'FS', 'PS', 'LS')[i % 4]}{1100 + i * 7}", f"Universal {('Igniter', 'Flame Sensor', 'Pressure Switch', 'Limit Switch')[i % 4]}", (13, 5, 14, 7)[i % 4], 2)

    # Thermostats
    for mfr, sub, part, desc, cost, pop in [
        ("Honeywell", "Programmable", "TH4110U2005", "T4 Pro 1H/1C Programmable", 41, 9), ("Honeywell", "Heat-Pump", "TH4210U2002", "T4 Pro 2H/1C Heat Pump", 47, 7),
        ("Honeywell", "Programmable", "TH6220U2000", "T6 Pro 2H/2C Programmable", 72, 6), ("Honeywell", "Heat-Pump", "TH6320U2008", "T6 Pro 3H/2C Heat Pump", 80, 5),
        ("Honeywell", "Smart Wi-Fi", "TH6320WF2003", "T6 Pro Wi-Fi 3H/2C", 112, 8), ("Honeywell", "Smart Wi-Fi", "THX321WFS2001W", "T10 Pro Smart with RedLINK", 148, 4),
        ("Honeywell", "Conventional", "TH1110D2009", "PRO 1000 1H/1C Non-Programmable", 23, 7), ("Honeywell", "Conventional", "TH3110D1008", "PRO 3000 1H/1C Non-Programmable", 34, 5),
        ("Emerson", "Smart Wi-Fi", "1F87U-42WF", "Sensi Smart Wi-Fi", 71, 7), ("Emerson", "Smart Wi-Fi", "1F95U-42WF", "Sensi Touch Smart Wi-Fi", 98, 4),
        ("Emerson", "Programmable", "1F83C-11PR", "80 Series 1H/1C Programmable", 37, 3), ("Emerson", "Heat-Pump", "1F85U-42PR", "80 Series Universal Heat Pump", 58, 3),
        ("Ecobee", "Smart Wi-Fi", "EB-STATE6P-01", "Smart Thermostat Premium Pro", 151, 5), ("Ecobee", "Smart Wi-Fi", "EB-STATE6LP-01", "Smart Thermostat Enhanced Pro", 118, 5),
        ("Nest", "Smart Wi-Fi", "T3008US", "Learning Thermostat Pro", 158, 3), ("Nest", "Smart Wi-Fi", "GA01334-US", "Nest Thermostat", 81, 3),
        ("Lennox", "Smart Wi-Fi", "ICOMFORT-S30", "iComfort S30 Smart Communicating Thermostat", 262, 4),
        ("Carrier", "Smart Wi-Fi", "SYSTXCCITC01-C", "Infinity Touch Control", 268, 3), ("Trane", "Smart Wi-Fi", "TCONT824AS52DB", "ComfortLink XL824 Control", 232, 3),
        ("Goodman", "Smart Wi-Fi", "CTK04AE", "ComfortNet Communicating Thermostat", 176, 2), ("Daikin", "Smart Wi-Fi", "DTST-ONE-ADA-A", "Daikin One+ Smart Thermostat", 214, 2),
    ]:
        c.add("Thermostat", sub, mfr, part, f"{desc} Thermostat" if "Thermostat" not in desc else desc, cost, pop, known=True)
    for mfr, prefix in (("Pro1", "T"), ("Braeburn", "")):
        for i, (sub, desc) in enumerate(product(("Programmable", "Conventional", "Heat-Pump", "Smart Wi-Fi"), ("1H/1C", "2H/2C", "3H/2C"))):
            c.add("Thermostat", sub, mfr, f"{prefix}{705 + i * 25}{'' if prefix else '0'}", f"{sub} {desc} Thermostat", 22 + i * 6, 2)

    # Compressors. No R-454B/R-32 numbers: none could be found to base them on.
    for cap, (motor, volts, k), series in product(
            (14, 16, 18, 20, 21, 24, 25, 26, 29, 31, 34, 36, 38, 39, 42, 44, 49, 51, 54, 57, 61, 67, 72, 83, 91, 103, 120, 137),
            (("PFV", "208/230-1", 1.0), ("TF5", "208/230-3", 1.05), ("TFD", "460-3", 1.08)), ("K5E", "K6E")):
        if motor == "PFV" and cap > 61:
            continue
        c.add("Compressor", "AC Scroll", "Copeland", f"ZP{cap}{series}-{motor}-830", f"{cap}K BTU {volts} Scroll Compressor R-410A",
              (340 + cap * 10.5) * k, 3 if motor == "PFV" else 1.2, "R-410A", known=(cap in (31, 54) and motor == "PFV" and series == "K5E"))
    for t in (24, 30, 32, 36, 40, 44, 49, 54, 61, 72):
        c.add("Compressor", "AC Scroll", "Danfoss", f"HRH0{t}U1LP6", f"{t}K BTU 208/230-1 Scroll Compressor R-410A", 330 + t * 10, 1, "R-410A")
        c.add("Compressor", "AC Reciprocating", "Bristol", f"H29A{t}3ABC", f"{t}K BTU 208/230-1 Compressor R-22", 420 + t * 10, 0.3, "R-22")


def _gases(c: _Catalog) -> None:
    names = {"National": "", "Solstice": "Honeywell ", "Chemours": "", "Arkema": "", "iGas": "", "A-Gas": "Reclaimed "}
    share = {"National": 3, "Solstice": 1.6, "Chemours": 1.6, "Arkema": 1, "iGas": 1.2, "A-Gas": 0.8}
    for gas, (lb, cost) in REFRIGERANTS.items():
        sizes = [(lb, 1.0)] + ([(100, 0.93)] if gas in ("R-410A", "R-22", "R-134a", "R-404A", "R-454B") else [])
        if gas in ("R-454B", "R-32"):
            sizes.append((25, 1.0))  # the size the 2024 bulletins refer to
        for mfr, (size, k) in product(names, sizes):
            if (mfr == "A-Gas") != (gas in ("R-22",) or (mfr == "A-Gas" and gas == "R-410A")) and mfr == "A-Gas":
                continue
            part = f"{size}{gas.replace('-', '')}" + ({"Solstice": "-H", "Chemours": "-C", "Arkema": "-F", "iGas": "-IG", "A-Gas": "-RC"}.get(mfr, ""))
            c.add("Refrigerant", gas, mfr, part, f"{names[mfr]}{gas} Refrigerant {size} lb Cylinder",
                  cost * size / lb * k * (0.94 if mfr in ("iGas", "A-Gas") else 1.0), share[mfr] * (1 if size == lb else 0.12), gas,
                  launch=date(2024, 5, 1) if gas == "R-454B" else None, known=mfr == "National" and size == lb)


def _refrigeration(c: _Catalog) -> None:
    for vol, conn, s in product((3, 5, 8, 16, 30, 41), ("2", "3", "4", "5", "6", "7"), ("-S", "")):
        c.add("Refrigeration", "Filter Drier", "Sporlan", f"C-{vol:02d}{conn}{s}", f'Catch-All Liquid Line Filter Drier {vol} cu in {conn}/8" {"Solder" if s else "Flare"}', 9 + vol * 0.7, 9 if (vol, conn, s) == (8, "3", "-S") else 1.5, known=(vol, conn, s) == (8, "3", "-S"))
        c.add("Refrigeration", "Filter Drier", "Danfoss", f"DML {vol:02d}{conn}{s[1:]}", f'Liquid Line Filter Drier {vol} cu in {conn}/8" {"Solder" if s else "Flare"}', 8.5 + vol * 0.7, 1)
        c.add("Refrigeration", "Filter Drier", "Emerson", f"EK-{vol:02d}{conn}{s[1:]}", f'Liquid Line Filter Drier {vol} cu in {conn}/8" {"Solder" if s else "Flare"}', 8 + vol * 0.65, 1)
    for body, (letter, gas), tons, eq in product(("F", "S", "EG", "Q"), (("S", "R-404A"), ("J", "R-134a"), ("D", "R-448A")), ("1/4", "1/2", "1", "1-1/2", "2", "3", "5"), ("E", "")):
        c.add("Refrigeration", "TXV", "Sporlan", f"{body}{letter}{eq}-{tons}-C", f"Thermostatic Expansion Valve {tons} Ton {gas}", 62 + len(tons) * 5, 0.5, gas)
    for i, (port, volts) in enumerate(product(("E3S130", "E5S130", "E6S140", "E9S240", "E14S250", "E19S270"), ("24V", "120V", "208-240V"))):
        c.add("Refrigeration", "Solenoid Valve", "Sporlan", f"{port}-{volts[:3]}", f"Solenoid Valve {volts} Coil", 54 + i * 3, 0.8)
    for part, desc, cost, pop in (("8145-20", "Defrost Timer 208/240V", 72, 7), ("8141-00", "Defrost Timer 120V", 68, 5), ("8045-20", "Defrost Timer 208/240V Pressure Terminated", 78, 2), ("9145-20", "Electronic Defrost Timer", 84, 2)):
        c.add("Refrigeration", "Defrost Timer", "Paragon", part, desc, cost, pop, known=True)
    for mfr, sub, part, desc, cost, pop in (("Ranco", "Temperature Control", "ETC-111000-000", "Electronic Temperature Control -30 to 220F", 66, 7), ("Ranco", "Temperature Control", "ETC-211000-000", "Two-Stage Electronic Temperature Control", 92, 3),
                                            ("Johnson Controls", "Temperature Control", "A419ABC-1C", "Electronic Temperature Control 120/240V", 46, 6), ("Johnson Controls", "Pressure Control", "P70AB-1C", "Low Pressure Control", 58, 3),
                                            ("Ranco", "Pressure Control", "O10-1402", "Low Pressure Control", 41, 4), ("Ranco", "Reversing Valve", "V2-410060-470", "Reversing Valve 1.3-2.5 Ton R-410A", 48, 3)):
        c.add("Refrigeration", sub, mfr, part, desc, cost, pop, known=True)
    for mfr, (prefix, kind, k), btuh in product(("Bohn", "Larkin"), (("ADT", "Air Defrost", 1.0), ("LET", "Electric Defrost", 1.45), ("BZ", "Large Electric Defrost", 1.9)), (40, 52, 70, 90, 104, 120, 140, 160, 180, 200, 260)):
        name = prefix if mfr == "Bohn" else {"ADT": "LCA", "LET": "LCE", "BZ": "LCB"}[prefix]
        c.add("Refrigeration", "Unit Cooler", mfr, f"{name}{btuh:03d}AEK", f"{btuh * 100:,} BTUH {kind} Unit Cooler", (250 + btuh * 3.4) * k, 0.5, known=(mfr, prefix, btuh) == ("Bohn", "ADT", 104))
    for hp, (temp, gas, k), (suffix, volts) in product(("0050", "0075", "0100", "0150", "0200", "0300", "0400", "0500", "0600"), (("M", "R-448A", 1.0), ("L", "R-449A", 1.18), ("H", "R-134a", 0.95)), (("CFV", "208/230-1"), ("TFC", "208/230-3"), ("TFD", "460-3"))):
        c.add("Refrigeration", "Condensing Unit", "Copeland", f"FFA{temp}-{hp}-{suffix}-072", f"{int(hp) / 100:g} HP {volts} Condensing Unit {gas}", (760 + int(hp) * 5.1) * k, 0.4, gas)
    c.add("Refrigeration", "Condensing Unit", "Copeland", "FPAK-010Z-CFV-072", "1 HP Scroll Condensing Unit 208/230-1", 1130, 1, known=True)
    for i, desc in enumerate(("Walk-In Door Closer", "Spring Hinge", "Safety Release Latch", "Strip Curtain Kit", "Door Gasket", "Door Sweep", "Heated Vent Port", "LED Vapor-Proof Fixture")):
        for size in range(4):
            c.add("Refrigeration", "Walk-In Hardware", "Kason", f"{1094 + i * 31}{size:05d}", f"{desc} Size {size + 1}", 24 + i * 6 + size * 5, 0.6)


def _install_materials(c: _Catalog) -> None:
    # Copper
    tube = ['1/4"', '3/8"', '1/2"', '5/8"', '3/4"', '7/8"', '1-1/8"', '1-3/8"', '1-5/8"', '2-1/8"']
    for mfr, base in (("Mueller", 1000), ("Cerro", 5000)):
        for (fi, (fit, cost)), (i, size) in product(enumerate((("90 Elbow", 1.1), ("45 Elbow", 1.2), ("Coupling", 0.6), ("Tee", 2.1), ("Cap", 0.5), ("Reducing Coupling", 0.9), ("Street Elbow", 1.3), ("P-Trap", 6.5))), enumerate(tube)):
            c.add("Copper", "Fitting", mfr, f"W-{base + fi * 20 + i:05d}", f"{size} ACR Copper {fit}", cost * (1 + i * 0.75), 1.5 if i in (1, 4, 5, 6) else 0.5)
        for (i, size), (form, ft) in product(enumerate(tube), (("Soft Coil", 50), ("Hard Drawn", 20), ("Hard Drawn", 10))):
            c.add("Copper", "ACR Tube", mfr, f"{'D' if form == 'Soft Coil' else 'A'}{i + 2:02d}{ft:03d}", f"{size} x {ft} ft ACR Tube {form}", ft * (0.55 + i * 0.52), 2 if i in (1, 4, 5, 6) else 0.6)
    sizes = [("1/4", "3/8"), ("1/4", "1/2"), ("1/4", "5/8"), ("3/8", "5/8"), ("3/8", "3/4"), ("3/8", "7/8"), ("3/8", "1-1/8"), ("1/2", "1-1/8")]
    for mfr, (i, (liq, suc)), (j, ft), ins in product(("Mueller", "JMF", "DiversiTech"), enumerate(sizes), enumerate((15, 25, 30, 35, 50, 100)), ("1/2", "3/4")):
        known = (mfr, liq, suc, ft, ins) == ("Mueller", "3/8", "7/8", 50, "3/4")
        c.add("Copper", "Line Set", mfr, "61430500" if known else {"Mueller": f"614{i}{j}{'5' if ins == '3/4' else '3'}00", "JMF": f"LS{i}{ft:03d}{ins[0]}", "DiversiTech": f"DLS{i}{ft:03d}{ins[0]}"}[mfr],
              f'{liq} x {suc} x {ins}" Insulated Line Set {ft} ft', ft * (1.7 + i * 0.75) * (1.1 if ins == "3/4" else 1), 5 if (liq, suc) in (("3/8", "7/8"), ("3/8", "3/4")) and ft in (25, 35, 50) else 1, known=known)
    for (i, size), (j, (fit, cost)) in product(enumerate(tube[:8]), enumerate((("Coupling", 7), ("90 Elbow", 9), ("Tee", 14), ("Reducer", 8), ("Cap", 6), ("Slip Coupling", 9)))):
        c.add("Copper", "Press Fitting", "RLS", f"RLS-{j + 1}{i:02d}", f"{size} ACR Press {fit}", cost * (1 + i * 0.35), 0.6)

    # Electrical
    for part, desc, cost, pop, mfr in (("DPF221RP", "30A Fused Disconnect", 12.5, 8, "Eaton"), ("DPF222RP", "60A Fused Disconnect", 14, 9, "Eaton"), ("DPB222RP", "60A Non-Fused Pull-Out Disconnect", 9.5, 10, "Eaton"),
                                       ("WN2060", "60A Non-Fused Pull-Out Disconnect", 9.8, 6, "Siemens"), ("AG3000", "HVAC Surge Protector 120/240V", 62, 6, "Intermatic"), ("T104", "24-Hour Mechanical Timer 208-277V", 42, 2, "Intermatic")):
        c.add("Electrical", "Disconnect" if "Disconnect" in desc else "Surge & Timer", mfr, part, desc, cost, pop, known=True)
    for size, ft, gauge, form in product(("1/2", "3/4"), (4, 6, 8), (6, 8, 10, 12), ("Non-Metallic", "Metallic")):
        known = (size, ft, gauge, form) == ("3/4", 6, 8, "Non-Metallic")
        c.add("Electrical", "Whip", "DiversiTech", "6-34-6" if known else f"{gauge}-{size[0]}{size[2]}-{ft}{'M' if form == 'Metallic' else 'N'}", f'{size}" x {ft} ft {form} Whip #{gauge} Wire', 9 + ft * 1.2 + (12 - gauge) * 1.4, 4 if ft == 6 else 1.2, known=known)
    for conductors, ft, kind in product((2, 3, 4, 5, 6, 7, 8, 10), (50, 100, 250, 500), ("CL2", "CL3P")):
        c.add("Electrical", "Thermostat Wire", "Southwire", f"18{conductors}{kind}{ft}", f"18/{conductors} {kind} Thermostat Wire {ft} ft", ft * conductors * 0.034 * (1.4 if kind == "CL3P" else 1), 4 if conductors in (5, 8) and ft == 250 else 0.8)
    for poles, amps, (mfr, fmt) in product((1, 2, 3), (15, 20, 25, 30, 35, 40, 45, 50, 60), (("Eaton", "BR{p}{a}"), ("Square D", "HOM{p}{a}"), ("Siemens", "Q{p}{a}"))):
        c.add("Electrical", "Breaker", mfr, fmt.format(p=poles, a=amps), f"{amps}A {poles}-Pole Circuit Breaker", 4.5 + poles * 4 + (poles == 3) * 30, 1.5 if poles == 2 else 0.4)
    for amps, kind in product((3, 5, 15, 20, 25, 30, 35, 40, 45, 50, 60), ("FRN-R", "ATC", "TR-R")):
        c.add("Electrical", "Fuse", "Eaton", f"{kind}-{amps}", f"{amps}A {kind} Fuse", 1.2 + amps * 0.05, 1)

    # Ductwork
    for (mfr, fmt), dia, r, jacket in product((("Hart & Cooley", "F118-{d}-{r}{j}"), ("Quietflex", "QF{d}R{r}{j}"), ("Thermaflex", "MKE{d}R{r}{j}")), (4, 5, 6, 7, 8, 9, 10, 12, 14, 16, 18, 20), ("4.2", "6", "8"), ("Silver", "Black")):
        c.add("Ductwork", "Flex Duct", mfr, fmt.format(d=dia, r=r.replace(".", ""), j=jacket[0]), f'{dia}" x 25 ft R-{r} {jacket} Flex Duct', (9 + dia * 2.7) * (0.8 + float(r) / 20), 4 if dia in (6, 7, 8, 10, 12) and r != "4.2" else 0.9)
    shapes = (("Adjustable Elbow 90", 3.4), ("Adjustable Elbow 45", 3.1), ("Wye", 11), ("Starter Collar", 2.6), ("Reducer", 4.5), ("Snap-Lock Pipe 5 ft", 7.4), ("Manual Damper", 6.5), ("Tee", 9), ("End Cap", 2.2), ("Coupling", 2.4), ("Take-Off with Damper", 6.8), ("Hanger Strap Kit", 3.9))
    for (mfr, base), (i, (shape, cost)), dia, gauge in product((("Royal Metal", "RM"), ("Global", "GL")), enumerate(shapes), (4, 5, 6, 7, 8, 9, 10, 12, 14, 16, 18, 20), (26, 30)):
        c.add("Ductwork", "Sheet Metal Fitting", mfr, f"{base}{i + 1:02d}{dia:02d}-{gauge}", f'{dia}" {shape} {gauge} ga', cost * (0.5 + dia / 12) * (1.25 if gauge == 26 else 1), 1.2 if dia in (6, 7, 8, 10, 12) else 0.4)
    for w, h, dia, kind in product((6, 8, 10, 12, 14), (6, 10, 12, 14), (5, 6, 7, 8, 10, 12), ("Straight Boot", "90 Boot")):
        if w >= h:
            continue
        c.add("Ductwork", "Boot", "Royal Metal", f"B{w}{h}{dia}{'S' if kind[0] == 'S' else 'E'}", f'{h}x{w}x{dia}" Insulated {kind}', 7 + w * h / 30 + dia * 0.3, 1.2 if dia in (6, 7, 8) else 0.4)
    for w, h, tall in product((14, 17, 21, 24), (18, 20, 24, 28), (24, 36, 48)):
        c.add("Ductwork", "Plenum", "Global", f"PL{w}{h}{tall}", f'{w}x{h}x{tall}" Insulated Plenum', 21 + w * h * tall / 900, 1.4)
    for thick, r in ((1, "4.3"), (1.5, "6.5"), (2, "8.7")):
        for facing in ("FSK", "Black Mat"):
            c.add("Ductwork", "Duct Board & Wrap", "Johns Manville", f"JM{int(thick * 10)}{facing[0]}", f'{thick}" R-{r} Duct Board 4x10 {facing}', 31 + thick * 17, 3)
            c.add("Ductwork", "Duct Board & Wrap", "Johns Manville", f"JMW{int(thick * 10)}{facing[0]}", f'{thick}" R-{r} Duct Wrap 48" x 50 ft {facing}', 38 + thick * 24, 2)

    # Grilles and registers
    dims = [(6, 6), (8, 4), (8, 6), (8, 8), (10, 4), (10, 6), (10, 8), (10, 10), (12, 4), (12, 6), (12, 8), (12, 12), (14, 4), (14, 6), (14, 8), (14, 14), (16, 16), (16, 20), (16, 25), (18, 18), (20, 14), (20, 16), (20, 20), (20, 25), (20, 30), (24, 12), (24, 24), (30, 14), (30, 20)]
    for (mfr, styles), (w, h), colour in product((("Hart & Cooley", (("672", "Return Grille"), ("673", "Return Filter Grille"), ("682M", "Sidewall Register"), ("661", "Ceiling Register"), ("421", "Floor Register"))),
                                                  ("TruAire", (("100", "Sidewall Register"), ("170", "Return Grille"), ("190", "Return Filter Grille"), ("210", "Floor Register"))),
                                                  ("Shoemaker", (("950", "Sidewall Register"), ("1050", "Return Grille"), ("FB1050", "Return Filter Grille")))), dims, ("White", "Brown")):
        for code, style in styles:
            if ("Return" not in style and w * h > 200) or ("Filter" in style and w * h < 160):
                continue
            known = (code, w, h, colour) == ("672", 12, 6, "White")
            c.add("Grille", style, mfr, "672-12X6W" if known else f"{code}-{w}X{h}{colour[0]}", f'{w}x{h}" {style} {colour}', (3.5 + w * h * 0.055) * (1.6 if "Filter" in style else 1) * (1.2 if mfr == "Hart & Cooley" else 0.85), (1.5 if colour == "White" else 0.2), known=known)

    # Filters and IAQ
    fsizes = [(w, h) for w in (10, 12, 14, 15, 16, 18, 20, 24) for h in (16, 18, 20, 24, 25, 30) if h >= w]
    for (mfr, fmt), (w, h), depth, merv in product((("Flanders", "80055.0{d}{w}{h}-{m}"), ("Glasfloss", "ZL{w}{h}{d}-M{m}")), fsizes, (1, 2, 4), (8, 11, 13)):
        c.add("Filter", f"MERV {merv}", mfr, fmt.format(w=w, h=h, d=depth, m=merv), f'{w}x{h}x{depth} MERV {merv} Pleated Filter (case of {6 if depth == 4 else 12})', (24 + w * h * 0.03) * (1 + (merv - 8) * 0.08) * (0.75 + depth * 0.25), (3 if (w, h) in ((16, 25), (20, 25), (20, 20), (16, 20), (24, 24)) else 0.5) * (1.6 if merv == 8 else 0.6))
    for w, h, merv in product((16, 20), (20, 25), (11, 13)):
        c.add("Filter", f"MERV {merv}", "Honeywell", f"FC100A1{'029' if (w, h, merv) == (16, 25, 11) else f'{w}{h}{merv}'}", f'{w}x{h}x4 MERV {merv} Media Air Filter', 31 + (merv - 11) * 4, 4)
    for part, sub, desc, cost, pop in (("600M", "Humidifier", "Whole-House Bypass Humidifier", 118, 4), ("800Z", "Humidifier", "Steam Humidifier", 710, 1), ("E070", "Dehumidifier", "70 Pint Whole-House Dehumidifier", 890, 2), ("E100V", "Dehumidifier", "100 Pint Whole-House Dehumidifier", 1080, 1),
                                       ("2210", "Air Cleaner", "Whole-House Media Air Cleaner 20x25", 152, 3), ("8126X", "Ventilation", "Fresh Air Ventilation Control System", 131, 2), ("35", "Humidifier", "Water Panel Evaporator #35", 7.5, 6), ("10", "Humidifier", "Water Panel Evaporator #10", 7.2, 4)):
        c.add("IAQ", sub, "Aprilaire", part, desc, cost, pop, known=True)
    for i in range(12):
        c.add("IAQ", "UV Light", "Fresh-Aire", f"TUV-{100 + i * 15}", f"{('UV-C Light Kit', 'Replacement UV Lamp', 'Dual-Lamp UV System')[i % 3]} {('24V', '120V')[i % 2]}", (128, 42, 236)[i % 3], 1)

    # Chemicals, tools, supplies
    for part, desc, cost, pop in (("4171-75", "Evap Foam No Rinse Coil Cleaner 18 oz", 9.2, 9), ("4291-08", "Nu-Brite Condenser Coil Cleaner 1 gal", 20, 8), ("4186-08", "Evap Pow'r-C Evaporator Coil Cleaner 1 gal", 24, 4), ("4300-75", "BakerClean Flush 18 oz", 13, 2), ("61010-01", "Pan Treatment Tablets", 11, 6), ("4051-06", "Rx-Acid Scavenger", 18, 2)):
        c.add("Chemical", "Coil & Condensate", "Nu-Calgon", part, desc, cost, pop, known=True)
    for i, (mfr, kind, desc) in enumerate(product(("Nu-Calgon", "Viper"), ("Leak Detection", "Coil & Condensate", "Lubricant", "Sealant"), ("8 oz", "1 qt", "1 gal", "2.5 gal", "5 gal"))):
        c.add("Chemical", kind, mfr, f"{'44' if mfr == 'Nu-Calgon' else 'RT'}{300 + i}", f"{ {'Leak Detection': 'Leak Detector', 'Coil & Condensate': 'Coil Cleaner', 'Lubricant': 'POE Refrigeration Oil', 'Sealant': 'Duct Sealant'}[kind]} {desc}", (6, 12, 21, 38, 66)[i % 5], 1.5)
    for mfr, sub, part, desc, cost, pop in (("Fieldpiece", "Manifold & Gauges", "SM480V", "SMAN Digital Manifold with Micron Gauge", 520, 3), ("Fieldpiece", "Manifold & Gauges", "SM382V", "SMAN Digital Manifold 3-Port", 390, 3), ("Fieldpiece", "Leak Detector", "DR82", "Infrared Refrigerant Leak Detector", 268, 4), ("Fieldpiece", "Meter", "SC440", "Clamp Meter True RMS", 118, 4), ("Fieldpiece", "Recovery", "MR45", "Digital Recovery Machine", 690, 2),
                                            ("Yellow Jacket", "Manifold & Gauges", "49967", "Titan 4-Valve Test and Charging Manifold", 188, 3), ("Yellow Jacket", "Recovery", "95760", "RecoverXLT Recovery Machine", 610, 1), ("JB", "Vacuum Pump", "DV-200N", "Platinum 7 CFM Vacuum Pump", 420, 3), ("JB", "Vacuum Pump", "DV-142N", "Platinum 5 CFM Vacuum Pump", 340, 3)):
        c.add("Tool", sub, mfr, part, desc, cost, pop, known=True)
    for (mfr, prefix), (i, (sub, desc, cost)) in product((("Fieldpiece", "FP"), ("Yellow Jacket", "4"), ("JB", "A3"), ("Klein", "K"), ("Milwaukee", "48-22-"), ("Malco", "M")), enumerate((("Hand Tool", "Tubing Cutter", 21), ("Hand Tool", "Nut Driver Set", 24), ("Hand Tool", "Swaging Tool", 48), ("Hand Tool", "Flaring Tool A2L", 86), ("Hose", "36 in Charging Hose Set", 46), ("Hose", "60 in Charging Hose Set", 58), ("Meter", "Digital Thermometer", 38), ("Meter", "Wireless Pipe Clamp Probe", 71), ("Meter", "Manometer", 92), ("Hand Tool", "Sheet Metal Snips", 19), ("Hand Tool", "Duct Knife", 12), ("Hand Tool", "Service Wrench", 11), ("Hand Tool", "Refrigerant Scale", 110), ("Hand Tool", "Fin Comb", 9)))):
        c.add("Tool", sub, mfr, f"{prefix}{1040 + i * 13}", desc, cost, 1)
    for size, thick, line in product(("24x24", "30x30", "32x32", "36x36", "40x40", "36x42", "48x48"), (2, 3), (("EL", "E-Lite Plastic"), ("UC", "UltraLite Concrete"))):
        w = size.replace("x", "")
        c.add("Supply", "Equipment Pad", "DiversiTech", f"{line[0]}{w}-{thick}", f'{line[1]} Equipment Pad {size}x{thick}"', 9 + int(w[:2]) ** 2 / 60 + thick * 3, 8 if (size, thick) == ("36x36", 3) else 2, known=(size, thick, line[0]) == ("36x36", 3, "EL"))
    for mfr, sub, part, desc, cost, pop in (("Little Giant", "Condensate Pump", "VCMA-20ULS", "Condensate Pump 80 GPH 115V", 42, 9), ("Little Giant", "Condensate Pump", "VCMA-15ULS", "Condensate Pump 65 GPH 115V", 38, 5), ("Little Giant", "Condensate Pump", "VCMA-20ULST", "Condensate Pump 80 GPH 115V with Tubing", 46, 4), ("Harris", "Brazing", "15620F1", "Stay-Silv 15 Brazing Rod 28 Sticks", 131, 6), ("Harris", "Brazing", "0620F1", "Dynaflow 6% Brazing Rod 1 lb", 62, 6), ("Harris", "Brazing", "SSWF7", "Stay-Silv White Brazing Flux 6.5 oz", 9, 3),
                                            ("Nashua", "Tape & Mastic", "324A", 'Foil Tape 2.5" x 60 yd', 16, 12), ("RectorSeal", "Condensate", "SS1", "Safe-T-Switch Overflow Switch", 17, 9), ("RectorSeal", "Condensate", "SS2", "Safe-T-Switch Auxiliary Switch", 15, 7), ("Trane", "A2L Starter Kit", "KIT-R454B-START", "A2L Tool Starter Kit R-454B", 612, 1)):
        c.add("Supply", sub, mfr, part, desc, cost, pop, refrigerant="R-454B" if "A2L" in sub else None, launch=date(2024, 7, 1) if "A2L" in sub else None, known=True)
    for i, (width, piece) in enumerate(product(("2.75", "3.75", "4.5"), ("Duct 8 ft", "Elbow", "Flat Elbow", "Coupler", "End Cap", "Wall Inlet", "Kit 14 ft"))):
        c.add("Supply", "Line Set Cover", "RectorSeal", f"SD{width.replace('.', '')}{i:02d}W", f'Slimduct {width}" {piece} White', (17, 6, 6, 4, 3, 8, 62)[i % 7], 1.6)
    for mfr, size, fit in product(("Charlotte Pipe", "Everflow"), ('1/2"', '3/4"', '1"', '1-1/4"', '2"', '3"'), ("90 Elbow", "45 Elbow", "Tee", "Coupling", "P-Trap", "Pipe 10 ft", "Cap", "Male Adapter", "Vent Kit")):
        c.add("Supply", "PVC & Venting", mfr, f"PVC-{_slug(size)}-{_slug(fit)[:8]}{'E' if mfr == 'Everflow' else ''}", f"{size} PVC {fit}", {"Pipe 10 ft": 5.2, "P-Trap": 3.4, "Vent Kit": 19}.get(fit, 0.9), 1.6 if size == '3/4"' else 0.6)
    for profile, length in product(("A", "B", "AX", "BX"), range(20, 101, 4)):
        c.add("Supply", "Belt", "Browning", f"{profile}{length}", f'{profile}-Section V-Belt {length}"', 5 + length * 0.13, 0.6)
    for i, (item, cost) in enumerate((("Zip Screws #8 x 1/2 (500 ct)", 14), ("Zip Screws #10 x 3/4 (500 ct)", 17), ("Duct Mastic 1 gal", 17), ("Duct Mastic 10.5 oz", 5), ('Panduit Strap 36" (50 ct)', 13), ('Pipe Insulation 7/8 x 3/4" 6 ft', 5.5), ('Pipe Insulation 3/4 x 1/2" 6 ft', 3.6), ("Vibration Pads 4x4 (4 ct)", 6), ("Wall Bracket Mini-Split 400 lb", 44), ("Secondary Drain Pan 30x60", 39), ("Condenser Riser Feet 4 ct", 12), ("Locking Refrigerant Caps (10 ct)", 21), ("Schrader Core Kit", 9), ("Nitrogen Regulator", 78), ("Lineset Flush Kit", 41), ("Roof Curb Adapter", 390))):
        for mfr in ("DiversiTech", "MARS", "Global"):
            c.add("Supply", "Curb & Roof" if "Curb" in item else "Installation Sundries", mfr, f"{'DT' if mfr == 'DiversiTech' else 'MS' if mfr == 'MARS' else 'GS'}{2010 + i * 11}", item, cost, 2 if cost < 60 else 0.8)


def build_catalog(seed: int = 42) -> pd.DataFrame:
    """Every product, one row each. ``launch`` and ``pop`` drive the order
    generator and are dropped before the table is written out."""
    rng = np.random.default_rng([seed, 1])
    c = _Catalog(rng)
    for build in (_equipment, _oem_parts, _aftermarket, _gases, _refrigeration, _install_materials):
        build(c)
    skus = pd.DataFrame(c.rows.values())

    brand_supplier = {b: f"SUP-{i + 1:03d}" for i, s in enumerate(SUPPLIERS) for b in s[5]}
    ids = {s[0]: f"SUP-{i + 1:03d}" for i, s in enumerate(SUPPLIERS)}
    skus["primary_supplier_id"] = skus["manufacturer"].map(brand_supplier)
    second = rng.random(len(skus)) < 0.12
    second &= ~skus["manufacturer"].isin(_SINGLE_SOURCE) & ~skus["category"].isin(["Refrigerant"])
    skus.loc[second, "primary_supplier_id"] = [ids[n] for n in rng.choice(_SECOND_SOURCES, second.sum())]
    return skus


def build_suppliers() -> pd.DataFrame:
    return pd.DataFrame([
        {"id": f"SUP-{i + 1:03d}", "name": name, "is_master": master, "primary_category": category,
         "payment_terms": terms, "lead_time_days": lead}
        for i, (name, master, category, terms, lead, _) in enumerate(SUPPLIERS)
    ])
