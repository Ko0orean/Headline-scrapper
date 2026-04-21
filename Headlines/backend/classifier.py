"""
Headline categorisation.

Two layers:

1. Keyword / rule-based tagging. Runs on every headline. Fast, free, offline.
2. Optional LLM enrichment via the Anthropic Messages API. Runs only when
   ANTHROPIC_API_KEY is set, and only on headlines the rules could not tag.
   Results are cached in SQLite so each headline is classified once.

In addition to topic/region/sector/religion, ``classify_rules`` also returns
a list of *mentioned countries* — countries referenced anywhere in the
title or summary. This powers the "articles about country X" filter, which
is semantically different from "articles from outlets based in country X".
"""

from __future__ import annotations

import json
import logging
import os
import re
from dataclasses import dataclass, field
from typing import List, Optional

log = logging.getLogger(__name__)


# ---- Taxonomy ---------------------------------------------------------------

TOPICS = [
    "Politics", "Business", "Markets", "Technology", "Science",
    "Health", "Environment", "Culture", "Sports", "Conflict",
    "Law", "Education", "Religion",
]

SECTORS = [
    "Energy", "Finance", "Healthcare", "Technology", "Defence",
    "Automotive", "Real Estate", "Retail", "Media", "Agriculture",
    "Telecom", "Transportation",
]

REGIONS = [
    "North America", "Latin America", "Europe", "Middle East",
    "Africa", "South Asia", "East Asia", "Southeast Asia",
    "Oceania", "Global",
]

RELIGIONS = [
    "Christianity", "Islam", "Judaism", "Hinduism", "Buddhism",
    "Sikhism", "Secular", None,
]


# ---- Keyword rules ----------------------------------------------------------

_TOPIC_RULES: dict[str, list[str]] = {
    "Markets":     ["stocks?", "bonds?", "treasur", "yields?", "s&p", "nasdaq", "dow jones", "equit", "bear market", "bull market", "ipo"],
    "Business":    ["merger", "acquisition", "earnings", "revenue", "profit", "ceo", "chief executive", "layoff", "startup"],
    "Technology":  ["ai ", "artificial intelligence", "chip", "semiconductor", "software", "algorithm", "cyber", "hacker", "silicon valley", "google|apple|microsoft|meta|amazon|nvidia|openai|anthropic"],
    "Science":     ["research", "study finds", "scientists?", "nasa", "spacex", "vaccine", "genome", "fusion", "physic", "quantum"],
    "Health":      ["hospital", "disease", "covid", "pandemic", "mental health", "who warns", "obesity", "cancer"],
    "Environment": ["climate", "emissions?", "renewable", "carbon", "wildfire", "flood", "drought", "biodiversity", "glacier"],
    "Politics":    ["election", "parliament", "congress", "senate", "president", "prime minister", "cabinet", "ballot", "vote"],
    "Sports":      ["world cup", "olympic", "champions league", "premier league", "nba", "nfl", "mlb", "f1", "formula 1", "wimbledon"],
    "Conflict":    ["war", "ceasefire", "airstrike", "invasion", "troops", "missile", "militant", "drone strike", "hostage"],
    "Law":         ["court", "judge", "indict", "lawsuit", "ruling", "supreme court", "verdict"],
    "Education":   ["school", "university", "curriculum", "student", "tuition"],
    "Religion":    ["pope", "vatican", "islam", "muslim", "hindu", "buddhist", "christian", "jewish", "synagogue", "mosque", "cathedral", "ramadan", "easter", "hajj", "diwali"],
    "Culture":     ["film", "movie", "album", "festival", "exhibition", "museum", "literature", "nobel prize in literature"],
}

_SECTOR_RULES: dict[str, list[str]] = {
    "Energy":         ["oil", "gas", "opec", "petroleum", "refinery", "solar", "wind farm", "nuclear plant", "lng"],
    "Finance":        ["bank", "fed ", "federal reserve", "ecb", "boe", "interest rate", "hedge fund", "private equity", "imf"],
    "Healthcare":     ["pharma", "drug", "biotech", "fda", "clinical trial", "vaccine"],
    "Technology":     ["ai ", "chip", "semiconductor", "software", "cyber", "platform", "cloud"],
    "Defence":        ["pentagon", "nato", "missile", "fighter jet", "submarine", "arms deal"],
    "Automotive":     ["tesla", "ford", "toyota", "ev ", "electric vehicle", "car sales"],
    "Real Estate":    ["housing", "mortgage", "property market", "real estate"],
    "Retail":         ["walmart", "amazon retail", "consumer spending", "shop"],
    "Media":          ["netflix", "disney", "box office", "streaming"],
    "Agriculture":    ["harvest", "farmer", "crop", "livestock", "grain"],
    "Telecom":        ["5g", "broadband", "fibre", "fiber optic", "verizon", "att", "vodafone"],
    "Transportation": ["airline", "boeing", "airbus", "shipping", "port of", "rail", "amtrak"],
}


# ---- Country-mention detection ---------------------------------------------

# Canonical name → list of aliases (lower-case, word-boundary-matched).
# Keep aliases precise to avoid false positives (e.g. "china" should not
# match "chinatown"; handled by \b word boundary in the compiled regex).
_COUNTRY_ALIASES: dict[str, list[str]] = {
    # North America
    "United States":     ["united states", "u\\.s\\.", "usa", "america", "american", "americans", "washington d\\.c\\.", "biden", "harris", "trump"],
    "Canada":            ["canada", "canadian", "canadians", "ottawa", "toronto"],
    "Mexico":            ["mexico", "mexican", "mexicans", "mexico city"],
    # Latin America
    "Brazil":            ["brazil", "brazilian", "brasilia", "rio de janeiro", "são paulo", "sao paulo"],
    "Argentina":         ["argentina", "argentinian", "buenos aires"],
    "Chile":             ["chile", "chilean", "santiago de chile"],
    "Colombia":          ["colombia", "colombian", "bogotá", "bogota"],
    "Venezuela":         ["venezuela", "venezuelan", "caracas"],
    "Cuba":              ["cuba", "cuban", "havana"],
    "Peru":              ["peru", "peruvian", "lima"],
    # Europe
    "United Kingdom":    ["united kingdom", "britain", "british", "england", "english", "scotland", "scottish", "wales", "welsh", "downing street", "westminster", "london"],
    "France":            ["france", "french", "paris", "élysée", "elysee", "macron"],
    "Germany":           ["germany", "german", "berlin", "munich", "hamburg", "bundestag"],
    "Spain":             ["spain", "spanish", "madrid", "barcelona"],
    "Italy":             ["italy", "italian", "rome", "milan"],
    "Netherlands":       ["netherlands", "dutch", "amsterdam", "the hague"],
    "Belgium":           ["belgium", "belgian", "brussels"],
    "Poland":            ["poland", "polish", "warsaw"],
    "Sweden":            ["sweden", "swedish", "stockholm"],
    "Norway":            ["norway", "norwegian", "oslo"],
    "Denmark":           ["denmark", "danish", "copenhagen"],
    "Finland":           ["finland", "finnish", "helsinki"],
    "Ireland":           ["ireland", "irish", "dublin"],
    "Portugal":          ["portugal", "portuguese", "lisbon"],
    "Greece":            ["greece", "greek", "athens"],
    "Austria":           ["austria", "austrian", "vienna"],
    "Switzerland":       ["switzerland", "swiss", "zurich", "geneva"],
    "Czech Republic":    ["czech republic", "czechia", "prague"],
    "Hungary":           ["hungary", "hungarian", "budapest"],
    "Romania":           ["romania", "romanian", "bucharest"],
    "Ukraine":           ["ukraine", "ukrainian", "kyiv", "kiev", "zelensky", "zelenskyy"],
    "Russia":            ["russia", "russian", "moscow", "kremlin", "putin", "st\\. petersburg"],
    # Middle East
    "Israel":            ["israel", "israeli", "tel aviv", "jerusalem", "netanyahu", "idf"],
    "Palestine":         ["palestine", "palestinian", "gaza", "west bank", "ramallah", "hamas"],
    "Iran":              ["iran", "iranian", "tehran", "ayatollah", "khamenei"],
    "Saudi Arabia":      ["saudi arabia", "saudi", "riyadh", "mbs ", "mohammed bin salman"],
    "United Arab Emirates": ["united arab emirates", "uae", "dubai", "abu dhabi"],
    "Qatar":             ["qatar", "qatari", "doha"],
    "Türkiye":           ["türkiye", "turkey", "turkish", "ankara", "istanbul", "erdogan"],
    "Lebanon":           ["lebanon", "lebanese", "beirut", "hezbollah"],
    "Syria":             ["syria", "syrian", "damascus"],
    "Iraq":              ["iraq", "iraqi", "baghdad"],
    "Yemen":             ["yemen", "yemeni", "sanaa", "houthi", "houthis"],
    "Jordan":            ["jordan", "jordanian", "amman"],
    # Africa
    "Egypt":             ["egypt", "egyptian", "cairo"],
    "Nigeria":           ["nigeria", "nigerian", "lagos", "abuja"],
    "South Africa":      ["south africa", "south african", "johannesburg", "cape town", "pretoria"],
    "Kenya":             ["kenya", "kenyan", "nairobi"],
    "Ethiopia":          ["ethiopia", "ethiopian", "addis ababa"],
    "Sudan":             ["sudan", "sudanese", "khartoum"],
    "Ghana":             ["ghana", "ghanaian", "accra"],
    "Morocco":           ["morocco", "moroccan", "rabat", "casablanca"],
    "Algeria":           ["algeria", "algerian", "algiers"],
    "Tunisia":           ["tunisia", "tunisian", "tunis"],
    "Libya":             ["libya", "libyan", "tripoli"],
    "Democratic Republic of the Congo": ["democratic republic of the congo", "drc", "kinshasa"],
    # South Asia
    "India":             ["india", "indian", "new delhi", "mumbai", "bengaluru", "bangalore", "modi"],
    "Pakistan":          ["pakistan", "pakistani", "islamabad", "karachi", "lahore"],
    "Bangladesh":        ["bangladesh", "bangladeshi", "dhaka"],
    "Sri Lanka":         ["sri lanka", "sri lankan", "colombo"],
    "Nepal":             ["nepal", "nepali", "nepalese", "kathmandu"],
    "Afghanistan":       ["afghanistan", "afghan", "kabul", "taliban"],
    # East Asia
    "China":             ["china", "chinese", "beijing", "shanghai", "shenzhen", "xi jinping", "ccp"],
    "Japan":             ["japan", "japanese", "tokyo", "osaka", "kyoto", "nikkei"],
    "South Korea":       ["south korea", "south korean", "seoul", "samsung", "lg electronics"],
    "North Korea":       ["north korea", "north korean", "pyongyang", "kim jong un", "dprk"],
    "Taiwan":            ["taiwan", "taiwanese", "taipei", "tsmc"],
    "Hong Kong":         ["hong kong"],
    "Mongolia":          ["mongolia", "mongolian", "ulaanbaatar"],
    # Southeast Asia
    "Indonesia":         ["indonesia", "indonesian", "jakarta"],
    "Vietnam":           ["vietnam", "vietnamese", "hanoi", "ho chi minh city", "saigon"],
    "Philippines":       ["philippines", "philippine", "manila"],
    "Thailand":          ["thailand", "thai", "bangkok"],
    "Malaysia":          ["malaysia", "malaysian", "kuala lumpur"],
    "Singapore":         ["singapore", "singaporean"],
    "Myanmar":           ["myanmar", "burma", "yangon", "naypyidaw"],
    "Cambodia":          ["cambodia", "cambodian", "phnom penh"],
    "Laos":              ["laos", "laotian", "vientiane"],
    "Brunei":            ["brunei", "bruneian"],
    # Oceania
    "Australia":         ["australia", "australian", "canberra", "sydney", "melbourne"],
    "New Zealand":       ["new zealand", "wellington", "auckland", "kiwi"],
    "Fiji":              ["fiji", "fijian", "suva"],
    "Papua New Guinea":  ["papua new guinea", "png"],
}


def _compile_country_rules() -> dict[str, re.Pattern]:
    return {
        name: re.compile(r"\b(" + "|".join(aliases) + r")\b", re.IGNORECASE)
        for name, aliases in _COUNTRY_ALIASES.items()
    }


_COUNTRY_RE = _compile_country_rules()


def detect_mentioned_countries(text: str) -> List[str]:
    """Return a sorted list of canonical country names mentioned in ``text``."""
    if not text:
        return []
    found = set()
    for name, pattern in _COUNTRY_RE.items():
        if pattern.search(text):
            found.add(name)
    return sorted(found)


def canonical_countries() -> List[str]:
    """All canonical country names the detector knows, sorted alphabetically."""
    return sorted(_COUNTRY_ALIASES.keys())


# Simple country → region mapping. Country matches are substring, case-insensitive.
_REGION_BY_COUNTRY: dict[str, str] = {
    # North America
    "united states": "North America", "u.s.": "North America", "us ": "North America",
    "canada": "North America", "mexico": "North America",
    # Latin America
    "brazil": "Latin America", "argentina": "Latin America", "chile": "Latin America",
    "colombia": "Latin America", "venezuela": "Latin America", "cuba": "Latin America",
    "peru": "Latin America",
    # Europe
    "uk": "Europe", "united kingdom": "Europe", "britain": "Europe", "france": "Europe",
    "germany": "Europe", "spain": "Europe", "italy": "Europe", "poland": "Europe",
    "ukraine": "Europe", "russia": "Europe", "netherlands": "Europe", "sweden": "Europe",
    "norway": "Europe", "finland": "Europe", "eu ": "Europe",
    # Middle East
    "israel": "Middle East", "gaza": "Middle East", "palestine": "Middle East",
    "iran": "Middle East", "saudi": "Middle East", "uae": "Middle East",
    "qatar": "Middle East", "turkey": "Middle East", "lebanon": "Middle East",
    "syria": "Middle East", "iraq": "Middle East", "yemen": "Middle East",
    # Africa
    "nigeria": "Africa", "kenya": "Africa", "south africa": "Africa", "egypt": "Africa",
    "ethiopia": "Africa", "sudan": "Africa", "ghana": "Africa", "morocco": "Africa",
    # South Asia
    "india": "South Asia", "pakistan": "South Asia", "bangladesh": "South Asia",
    "sri lanka": "South Asia", "nepal": "South Asia", "afghanistan": "South Asia",
    # East Asia
    "china": "East Asia", "japan": "East Asia", "south korea": "East Asia",
    "north korea": "East Asia", "taiwan": "East Asia", "hong kong": "East Asia",
    # Southeast Asia
    "indonesia": "Southeast Asia", "vietnam": "Southeast Asia", "philippines": "Southeast Asia",
    "thailand": "Southeast Asia", "malaysia": "Southeast Asia", "singapore": "Southeast Asia",
    "myanmar": "Southeast Asia",
    # Oceania
    "australia": "Oceania", "new zealand": "Oceania", "fiji": "Oceania",
}

_RELIGION_RULES: dict[str, list[str]] = {
    "Christianity": ["pope", "vatican", "christian", "catholic", "protestant", "orthodox church", "evangelical"],
    "Islam":        ["islam", "muslim", "mosque", "ramadan", "hajj", "shia", "sunni", "quran"],
    "Judaism":      ["jewish", "synagogue", "rabbi", "hanukkah", "yom kippur", "torah"],
    "Hinduism":     ["hindu", "diwali", "bjp temple", "ram mandir"],
    "Buddhism":     ["buddhist", "dalai lama", "monastery"],
    "Sikhism":      ["sikh", "gurdwara", "khalistan"],
}


def _compile(rules: dict[str, list[str]]) -> dict[str, re.Pattern]:
    return {
        label: re.compile(r"\b(" + "|".join(patterns) + r")\b", re.IGNORECASE)
        for label, patterns in rules.items()
    }


_TOPIC_RE = _compile(_TOPIC_RULES)
_SECTOR_RE = _compile(_SECTOR_RULES)
_RELIGION_RE = _compile(_RELIGION_RULES)


@dataclass
class Classification:
    topic: Optional[str] = None
    region: Optional[str] = None
    sector: Optional[str] = None
    religion: Optional[str] = None
    mentioned_countries: List[str] = field(default_factory=list)
    method: str = "rules"


def classify_rules(title: str, summary: str = "", outlet_country: str = "") -> Classification:
    """Deterministic first-pass classification. Never calls the network."""
    text = f"{title} {summary}".lower()

    topic = _first_match(text, _TOPIC_RE)
    sector = _first_match(text, _SECTOR_RE)
    religion = _first_match(text, _RELIGION_RE)

    # Country mentions (canonical names).
    mentioned = detect_mentioned_countries(f"{title} {summary}")

    # Region: prefer first mentioned country's region; fall back to outlet origin.
    region: Optional[str] = None
    if mentioned:
        for name in mentioned:
            reg = _REGION_BY_COUNTRY.get(name.lower())
            if reg:
                region = reg
                break
    if region is None:
        for needle, reg in _REGION_BY_COUNTRY.items():
            if needle in text:
                region = reg
                break
    if region is None and outlet_country:
        region = _REGION_BY_COUNTRY.get(outlet_country.lower())

    return Classification(topic=topic, region=region, sector=sector,
                          religion=religion, mentioned_countries=mentioned,
                          method="rules")


def _first_match(text: str, patterns: dict[str, re.Pattern]) -> Optional[str]:
    for label, pat in patterns.items():
        if pat.search(text):
            return label
    return None


# ---- Optional LLM enrichment ------------------------------------------------

_SYSTEM_PROMPT = f"""You are a news-headline classifier. Given a single headline \
(plus optional summary), output compact JSON with these keys:

  topic    - one of: {", ".join(TOPICS)} or null
  region   - one of: {", ".join(REGIONS)} or null
  sector   - one of: {", ".join(SECTORS)} or null
  religion - one of: {", ".join(r for r in RELIGIONS if r)} or null

Rules:
- Only assign 'religion' if the headline is substantively about religion; \
  otherwise null.
- 'sector' applies only to business / industry stories; otherwise null.
- Prefer the most specific region (e.g. 'Middle East' over 'Global') when one \
  country is clearly central.
- Return ONLY JSON. No prose."""


def classify_with_llm(title: str, summary: str = "") -> Optional[Classification]:
    """Call the Anthropic API to tag a single headline. Returns None on error."""
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return None

    try:
        import anthropic  # type: ignore
    except ImportError:
        log.warning("anthropic package not installed; skipping LLM classification")
        return None

    try:
        client = anthropic.Anthropic(api_key=api_key)
        message = client.messages.create(
            model=os.environ.get("ANTHROPIC_MODEL", "claude-haiku-4-5-20251001"),
            max_tokens=200,
            system=_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": f"Headline: {title}\nSummary: {summary}"}],
        )
        text = ""
        for block in message.content:
            if getattr(block, "type", None) == "text":
                text = block.text
                break
        data = json.loads(_extract_json(text))
        return Classification(
            topic=_coerce(data.get("topic"), TOPICS),
            region=_coerce(data.get("region"), REGIONS),
            sector=_coerce(data.get("sector"), SECTORS),
            religion=_coerce(data.get("religion"), [r for r in RELIGIONS if r]),
            mentioned_countries=detect_mentioned_countries(f"{title} {summary}"),
            method="llm",
        )
    except Exception as exc:  # noqa: BLE001 - classifier must never break ingest
        log.warning("LLM classification failed: %s", exc)
        return None


def _extract_json(text: str) -> str:
    """Grab the first {...} block from Claude's response, tolerant of chatter."""
    match = re.search(r"\{[^{}]*\}", text, re.DOTALL)
    return match.group(0) if match else text


def _coerce(value, allowed: list[str]) -> Optional[str]:
    if value in (None, "", "null"):
        return None
    return value if value in allowed else None
