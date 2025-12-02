# qa_engine.py
import io
from functools import lru_cache
from typing import Dict, Iterable, Tuple

import pandas as pd
from rapidfuzz import process, fuzz
from spellchecker import SpellChecker

# ---------------- CONFIG ----------------
canonical_manufacturers = [
    "A&A Electrical", "A.O. Smith", "AAON", "ABB", "ACME", "Actionair",
    "Adalet", "Addvent", "ADT", "Advanced", "AED", "AEG", "Air Vent Technology",
    "AIRCO", "AirPower", "Airvent", "Allen-Bradley", "ALMiG", "Altronix", "AmbiRad",
    "ANSUL", "Aquafil", "Aquatron", "Aquilar", "Arcotronics", "Arctic Chill", "Ariston",
    "Armitage Shanks", "ASCO", "Asec Security", "Aspen Pumps", "Astroplast", "ATC",
    "Atlas Copco", "Atlas Security Doors", "ATP Electronics", "Avantco", "Avigilon",
    "Baldor", "Barduct Busbar", "Baumatic", "Beko", "Belimo", "Bell & Gossett",
    "Bellling", "Black Teknigas", "Bosch", "Bower Electricals Ltd", "Bradford-White",
    "Bristan", "BRITA", "Brook Hansen", "Candy", "Carrier", "Caterlite", "CCL Veloduct",
    "Centrimaster", "Chefs Range", "CIAT", "CJ Ringwood", "Cleaver-Brooks", "Coffing",
    "ComfortAir", "Cookworks", "Cooleraid", "CP Electronics", "Crabtree", "Cram-A-lot",
    "Crawford Controls Ltd", "Crest Medical Ltd", "Crestron", "C-TEC", "Dab Pumps",
    "Daikin", "Dalair", "Dale Power Solutions", "Dan Dryer", "Dantech", "Dayton",
    "Defibtech", "Delta Control Systems Ltd", "Delta T", "Demag", "Denco", "Dimplex",
    "Dorma", "dormakaba", "Dorman Smith", "Durasteel", "Dyson", "Eastron", "Eaton",
    "Ecolab", "Electrolux", "Elektrogas", "ELGI", "Elite Fire", "Elkay", "Elster",
    "Emlite", "Emmeti", "Empower", "Entryphone", "Envirotech Alarms Ltd", "Evac+Chair",
    "Exide", "FAAC", "FAAST", "Fabricated Products", "Falcon Enamelware", "Fire Alarm Systems",
    "FlaktGroup", "Flamco", "Flamefast", "Floton", "Frigidaire", "Fujitsu", "Gardner Denver",
    "Gastoline", "Gorbel", "Goulds Pumps", "Great Lakes Air", "Greenheck", "Greenwood Airvac",
    "Grohe", "Grundfos", "Hager", "Hart & Cooley", "Hartzell", "Hastings HVAC", "Hawco",
    "Hawker", "Heatcraft", "Heatrae Sadia", "Heatstore", "Henderson-Bostwick", "Hikvision",
    "Hiross", "Hisense", "Hitachi", "Hitec Power Protection", "Hobart", "Holden & Brooke",
    "Hollands Heating", "Honeywell", "Hoover", "Hormann", "Hoshizaki", "Hotpoint", "Hoval",
    "Hyco", "HypaClens", "Ice-A-Cool", "Ideal", "Igenix", "Indesit", "Industrial Air Conditioning",
    "Industrial Devices", "Ingersoll Rand", "Insect-O-Cuter", "Intercall", "Invertek", "Karser",
    "Kentec", "Kenwood", "Key Elevators", "Kohler", "Kutzner + Weber", "Lamona", "Landis+Gyr",
    "Landon Kingsway", "Lavazza", "Legrand", "Levante", "LG", "Liftmaster", "Lincat", "Lodestar",
    "Lowara", "LV Power Solutions", "MagVent", "Manguard", "Manitowoc", "Manrose", "Marathon Electric",
    "Massey Colbeck", "Max-Pak", "MCCB", "McQuay|Daikin", "Megaflo", "MEM | Eaton", "Memshield | Eaton",
    "Merlin Gerin | Schneider Electric", "Metrix Electronics", "Miele", "Mikrofill", "Mindray", "Mira",
    "Mitsubishi", "MK | Honeywell", "Modine", "Moffat", "Morphy Richards", "Motivair Compressors",
    "Nergeco", "Nespresso", "NETGEAR", "Newlec", "Niglon", "Nuaire", "Ormandy Rycroft", "Otis",
    "Ottermill", "Overhead Door", "Panasonic", "Paxton Access", "Penn", "Pentair", "Petbow", "Phillips",
    "phs", "Polar", "Polycom", "Powrmatic", "Prime Switchgear Ltd", "Proteus", "Pullen Pump", "Pump Practitioners",
    "Quooker", "Rational", "Raychem", "Raynor", "Redring", "Remeha", "Reznor", "Riello", "Rite-Hite",
    "Roof Units Group", "Russell Hobbs", "Ryefield", "Rytec", "Safelab", "SafetyMax", "Samsung",
    "Samuel Pressure Vessel", "Saniflo", "Satchwell | Schneider Electric", "Schindler Elevator", "Schneider Electric",
    "SE Controls", "Security Control System", "Siemens", "SigTEL", "Silvent", "Simplex", "Sony",
    "Sperian | Honeywell", "Square D | Schneider Electric", "Stannah", "Star Refrigeration", "Stiebel", "Switchgear Services",
    "Systemair", "Tecnik", "Texecom", "The Alarm Company", "Thermal Solutions", "Thermotek", "Toshiba", "Trace Heating",
    "Trane", "Trend Control | Honeywell", "Trinity Fire & Security Systems", "Triton", "Truesense", "Twin City Fan & Blower",
    "Tyco Fire", "Unicat", "USystems", "Vaillant", "Vapac", "Vent-Axia", "Vertiv", "VES Ltd", "VESDA",
    "VForce", "Vickroy Fire Tech", "Videx Security", "Vortice", "Voyager", "Waterlogic", "Wayne Dalton",
    "Weather-Rite", "Whirpool", "Wilo", "World Dryer", "Wylex", "Xlerator Excel", "Xpelair", "Xtralis",
    "Yale", "YORK", "Zanussi", "Ziehl-Abegg", "Zilmet", "Zip Water", "Walchem", "Yorkshire Switchgear", "Zilmet"
]


@lru_cache(maxsize=1)
def get_spellchecker() -> SpellChecker:
    return SpellChecker()


@lru_cache(maxsize=1)
def get_manufacturer_lists() -> Tuple[Tuple[str, ...], Tuple[str, ...]]:
    lower = tuple(m.lower() for m in canonical_manufacturers)
    canon = tuple(canonical_manufacturers)
    return lower, canon


def fast_normalize_manufacturer_unique(
    values: Iterable[str],
    fuzzy_threshold: int = 80,
) -> Dict[str, str]:
    lower_list, canon_list = get_manufacturer_lists()
    mapping: Dict[str, str] = {}

    for raw in values:
        if pd.isnull(raw):
            continue
        name_norm = str(raw).strip().lower()
        if not name_norm:
            continue

        # 1) Exact
        if name_norm in lower_list:
            idx = lower_list.index(name_norm)
            mapping[raw] = canon_list[idx]
            continue

        # 2) Prefix
        matched = False
        for i, m in enumerate(lower_list):
            if len(name_norm) >= 4 and name_norm.startswith(m[:4]):
                mapping[raw] = canon_list[i]
                matched = True
                break
        if matched:
            continue

        # 3) Fuzzy
        match, score, idx = process.extractOne(
            name_norm,
            lower_list,
            scorer=fuzz.token_sort_ratio,
        )
        if score >= fuzzy_threshold:
            mapping[raw] = canon_list[idx]
        else:
            mapping[raw] = raw

    return mapping


def fast_spell_correct_unique(values: Iterable[str]) -> Dict[str, str]:
    spell = get_spellchecker()
    mapping: Dict[str, str] = {}

    for text in values:
        if pd.isnull(text):
            continue
        s = str(text)
        if not any(c.isalpha() for c in s):
            mapping[text] = s
            continue

        words = s.split()
        corrected = []
        for w in words:
            if len(w) <= 2 or w.isdigit():
                corrected.append(w)
                continue
            cw = spell.correction(w)
            corrected.append(cw or w)
        mapping[text] = " ".join(corrected)

    return mapping


def location_check(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["Location_Check"] = df["Floor Name"].astype(str) + "-" + df["Space Name"].astype(str)
    df["Location_Duplicate"] = df["Location_Check"].duplicated(keep=False)
    return df


def detect_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    if {"Make", "Asset description", "Asset Number (Barcode)"}.issubset(df.columns):
        df["Duplicate_Flag"] = df.duplicated(
            subset=["Make", "Asset description", "Asset Number (Barcode)"],
            keep=False
        )
    return df


def run_qa_on_workbook(
    file_bytes: bytes,
    run_manu: bool = False,
    run_spell: bool = False,
) -> Dict[str, pd.DataFrame]:
    """
    High-level engine: given Excel file bytes and options,
    return dict of sheet_name -> processed DataFrame.
    """
    sheets = pd.read_excel(io.BytesIO(file_bytes), sheet_name=None)
    output: Dict[str, pd.DataFrame] = {}

    for sheet_name, df in sheets.items():
        df = df.copy()

        if run_manu and "Make" in df.columns:
            uniq_makes = df["Make"].dropna().unique()
            make_map = fast_normalize_manufacturer_unique(uniq_makes)
            df["Manufacturer_Normalized"] = df["Make"].map(make_map).fillna(df["Make"])

        if run_spell and "Asset description" in df.columns:
            uniq_desc = df["Asset description"].dropna().unique()
            desc_map = fast_spell_correct_unique(uniq_desc)
            df["Asset_Description_Corrected"] = df["Asset description"].map(desc_map).fillna(
                df["Asset description"]
            )

        if {"Floor Name", "Space Name"}.issubset(df.columns):
            df = location_check(df)

        df = detect_duplicates(df)

        output[sheet_name] = df

    return output


def write_workbook_to_bytes(sheets: Dict[str, pd.DataFrame]) -> bytes:
    """
    Take dict of sheet_name -> DataFrame and return Excel as bytes.
    """
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        for name, df in sheets.items():
            df.to_excel(writer, sheet_name=name, index=False)
    buffer.seek(0)
    return buffer.getvalue()
