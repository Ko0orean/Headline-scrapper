"""
Country-group memberships (OECD, G20, G7, EU, AU, APAC, OPEC, BRICS, ASEAN).

Membership as of May 2025. Country names use the same canonical form the
app uses elsewhere (matching ``Outlet.country``).

References
----------
* G7:     https://en.wikipedia.org/wiki/G7
* G20:    https://www.g20.org (members)
* OECD:   https://www.oecd.org/about/members-and-partners/
* EU:     https://european-union.europa.eu/principles-countries-history/country-profiles_en
* AU:     African Union — 55 member states.
* ASEAN:  Association of Southeast Asian Nations — 10 members.
* OPEC:   12 members as of 2024 (Angola left in Jan 2024).
* BRICS:  Brazil, Russia, India, China, South Africa + Egypt, Ethiopia, Iran,
          UAE (all joined Jan 2024) and Indonesia (joined Jan 2025).
* APAC:   no formal list; we use a commonly-accepted broad definition.
"""

from __future__ import annotations

from typing import Dict, List


G7: List[str] = [
    "Canada", "France", "Germany", "Italy", "Japan",
    "United Kingdom", "United States",
]

G20: List[str] = [
    "Argentina", "Australia", "Brazil", "Canada", "China", "France", "Germany",
    "India", "Indonesia", "Italy", "Japan", "Mexico", "Russia", "Saudi Arabia",
    "South Africa", "South Korea", "Türkiye", "United Kingdom", "United States",
    # Bloc seats (EU + African Union added 2023)
]

OECD: List[str] = [
    "Australia", "Austria", "Belgium", "Canada", "Chile", "Colombia",
    "Costa Rica", "Czech Republic", "Denmark", "Estonia", "Finland", "France",
    "Germany", "Greece", "Hungary", "Iceland", "Ireland", "Israel", "Italy",
    "Japan", "Latvia", "Lithuania", "Luxembourg", "Mexico", "Netherlands",
    "New Zealand", "Norway", "Poland", "Portugal", "Slovakia", "Slovenia",
    "South Korea", "Spain", "Sweden", "Switzerland", "Türkiye",
    "United Kingdom", "United States",
]

EU: List[str] = [
    "Austria", "Belgium", "Bulgaria", "Croatia", "Cyprus", "Czech Republic",
    "Denmark", "Estonia", "Finland", "France", "Germany", "Greece", "Hungary",
    "Ireland", "Italy", "Latvia", "Lithuania", "Luxembourg", "Malta",
    "Netherlands", "Poland", "Portugal", "Romania", "Slovakia", "Slovenia",
    "Spain", "Sweden",
]

AU: List[str] = [
    "Algeria", "Angola", "Benin", "Botswana", "Burkina Faso", "Burundi",
    "Cabo Verde", "Cameroon", "Central African Republic", "Chad", "Comoros",
    "Democratic Republic of the Congo", "Republic of the Congo",
    "Côte d'Ivoire", "Djibouti", "Egypt", "Equatorial Guinea", "Eritrea",
    "Eswatini", "Ethiopia", "Gabon", "Gambia", "Ghana", "Guinea",
    "Guinea-Bissau", "Kenya", "Lesotho", "Liberia", "Libya", "Madagascar",
    "Malawi", "Mali", "Mauritania", "Mauritius", "Morocco", "Mozambique",
    "Namibia", "Niger", "Nigeria", "Rwanda", "São Tomé and Príncipe",
    "Senegal", "Seychelles", "Sierra Leone", "Somalia", "South Africa",
    "South Sudan", "Sudan", "Tanzania", "Togo", "Tunisia", "Uganda",
    "Zambia", "Zimbabwe", "Sahrawi Arab Democratic Republic",
]

# APAC has no single agreed list; this follows the UN geoscheme for Asia
# and Oceania, intersected with common industry usage. Hong Kong and
# Taiwan are included as they appear as outlet countries.
APAC: List[str] = [
    "Australia", "Bangladesh", "Bhutan", "Brunei", "Cambodia", "China",
    "Fiji", "Hong Kong", "India", "Indonesia", "Japan", "Laos", "Malaysia",
    "Maldives", "Mongolia", "Myanmar", "Nepal", "New Zealand", "North Korea",
    "Pakistan", "Papua New Guinea", "Philippines", "Singapore", "South Korea",
    "Sri Lanka", "Taiwan", "Thailand", "Vietnam",
]

# OPEC — 12 members as of 2024 (Angola departed January 2024).
OPEC: List[str] = [
    "Algeria", "Republic of the Congo", "Equatorial Guinea", "Gabon", "Iran",
    "Iraq", "Kuwait", "Libya", "Nigeria", "Saudi Arabia",
    "United Arab Emirates", "Venezuela",
]

# BRICS — post-expansion membership as of January 2025.
BRICS: List[str] = [
    "Brazil", "Russia", "India", "China", "South Africa",
    "Egypt", "Ethiopia", "Iran", "United Arab Emirates", "Indonesia",
]

ASEAN: List[str] = [
    "Brunei", "Cambodia", "Indonesia", "Laos", "Malaysia", "Myanmar",
    "Philippines", "Singapore", "Thailand", "Vietnam",
]


GROUPS: Dict[str, List[str]] = {
    "G7": G7,
    "G20": G20,
    "OECD": OECD,
    "EU": EU,
    "AU": AU,
    "APAC": APAC,
    "OPEC": OPEC,
    "BRICS": BRICS,
    "ASEAN": ASEAN,
}


# Display-friendly descriptions for UI tooltips.
GROUP_LABELS: Dict[str, str] = {
    "G7":    "Group of Seven — 7 advanced economies",
    "G20":   "Group of Twenty — 19 nations + EU + AU",
    "OECD":  "Organisation for Economic Co-operation and Development — 38 members",
    "EU":    "European Union — 27 member states",
    "AU":    "African Union — 55 member states",
    "APAC":  "Asia-Pacific region",
    "OPEC":  "Organization of the Petroleum Exporting Countries — 12 members",
    "BRICS": "BRICS — 10 members (post-2025 expansion)",
    "ASEAN": "Association of Southeast Asian Nations — 10 members",
}
