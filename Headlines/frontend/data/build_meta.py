"""Build countries-meta.json: maps TopoJSON numeric IDs to display + region."""
import json

REGIONS = {
    "NA": "North America", "LA": "Latin America", "EU": "Europe",
    "ME": "Middle East", "AF": "Africa", "SA": "South Asia",
    "EA": "East Asia", "SE": "Southeast Asia", "OC": "Oceania",
    "AN": None,
}

# Keys are zero-padded 3-digit numeric ISO 3166-1 codes to match the
# world-atlas TopoJSON exactly.
META = {
    # North America
    "124": ("Canada", "NA"),
    "840": ("United States of America", "NA"),
    "304": ("Greenland", "NA"),
    # Latin America & Caribbean
    "484": ("Mexico", "LA"), "320": ("Guatemala", "LA"),
    "222": ("El Salvador", "LA"), "340": ("Honduras", "LA"),
    "558": ("Nicaragua", "LA"), "188": ("Costa Rica", "LA"),
    "591": ("Panama", "LA"), "192": ("Cuba", "LA"),
    "214": ("Dominican Republic", "LA"), "332": ("Haiti", "LA"),
    "388": ("Jamaica", "LA"), "630": ("Puerto Rico", "LA"),
    "084": ("Belize", "LA"), "044": ("Bahamas", "LA"),
    "780": ("Trinidad and Tobago", "LA"),
    "032": ("Argentina", "LA"), "068": ("Bolivia", "LA"),
    "076": ("Brazil", "LA"), "152": ("Chile", "LA"),
    "170": ("Colombia", "LA"), "218": ("Ecuador", "LA"),
    "328": ("Guyana", "LA"), "600": ("Paraguay", "LA"),
    "604": ("Peru", "LA"), "740": ("Suriname", "LA"),
    "858": ("Uruguay", "LA"), "862": ("Venezuela", "LA"),
    "238": ("Falkland Islands", "LA"),
    # Europe
    "008": ("Albania", "EU"), "020": ("Andorra", "EU"),
    "040": ("Austria", "EU"), "112": ("Belarus", "EU"),
    "056": ("Belgium", "EU"), "070": ("Bosnia and Herzegovina", "EU"),
    "100": ("Bulgaria", "EU"), "191": ("Croatia", "EU"),
    "196": ("Cyprus", "EU"), "203": ("Czechia", "EU"),
    "208": ("Denmark", "EU"), "233": ("Estonia", "EU"),
    "246": ("Finland", "EU"), "250": ("France", "EU"),
    "276": ("Germany", "EU"), "300": ("Greece", "EU"),
    "348": ("Hungary", "EU"), "352": ("Iceland", "EU"),
    "372": ("Ireland", "EU"), "380": ("Italy", "EU"),
    "428": ("Latvia", "EU"), "438": ("Liechtenstein", "EU"),
    "440": ("Lithuania", "EU"), "442": ("Luxembourg", "EU"),
    "470": ("Malta", "EU"), "498": ("Moldova", "EU"),
    "499": ("Montenegro", "EU"), "528": ("Netherlands", "EU"),
    "807": ("North Macedonia", "EU"), "578": ("Norway", "EU"),
    "616": ("Poland", "EU"), "620": ("Portugal", "EU"),
    "642": ("Romania", "EU"), "688": ("Serbia", "EU"),
    "703": ("Slovakia", "EU"), "705": ("Slovenia", "EU"),
    "724": ("Spain", "EU"), "752": ("Sweden", "EU"),
    "756": ("Switzerland", "EU"), "792": ("Turkey", "EU"),
    "804": ("Ukraine", "EU"), "826": ("United Kingdom", "EU"),
    "643": ("Russia", "EU"), "248": ("Aland", "EU"),
    "234": ("Faroe Islands", "EU"), "292": ("Gibraltar", "EU"),
    # Middle East
    "051": ("Armenia", "ME"), "031": ("Azerbaijan", "ME"),
    "048": ("Bahrain", "ME"), "268": ("Georgia", "ME"),
    "364": ("Iran", "ME"), "368": ("Iraq", "ME"),
    "376": ("Israel", "ME"), "400": ("Jordan", "ME"),
    "414": ("Kuwait", "ME"), "422": ("Lebanon", "ME"),
    "512": ("Oman", "ME"), "275": ("Palestine", "ME"),
    "634": ("Qatar", "ME"), "682": ("Saudi Arabia", "ME"),
    "760": ("Syria", "ME"), "784": ("United Arab Emirates", "ME"),
    "887": ("Yemen", "ME"),
    # Central Asia -> grouped as ME for this app
    "398": ("Kazakhstan", "ME"), "417": ("Kyrgyzstan", "ME"),
    "762": ("Tajikistan", "ME"), "795": ("Turkmenistan", "ME"),
    "860": ("Uzbekistan", "ME"),
    # Africa
    "012": ("Algeria", "AF"), "024": ("Angola", "AF"),
    "204": ("Benin", "AF"), "072": ("Botswana", "AF"),
    "854": ("Burkina Faso", "AF"), "108": ("Burundi", "AF"),
    "120": ("Cameroon", "AF"), "140": ("Central African Republic", "AF"),
    "148": ("Chad", "AF"),
    "180": ("Democratic Republic of the Congo", "AF"),
    "178": ("Republic of the Congo", "AF"),
    "384": ("Ivory Coast", "AF"), "262": ("Djibouti", "AF"),
    "818": ("Egypt", "AF"), "226": ("Equatorial Guinea", "AF"),
    "232": ("Eritrea", "AF"), "231": ("Ethiopia", "AF"),
    "266": ("Gabon", "AF"), "270": ("Gambia", "AF"),
    "288": ("Ghana", "AF"), "324": ("Guinea", "AF"),
    "624": ("Guinea-Bissau", "AF"), "404": ("Kenya", "AF"),
    "426": ("Lesotho", "AF"), "430": ("Liberia", "AF"),
    "434": ("Libya", "AF"), "450": ("Madagascar", "AF"),
    "454": ("Malawi", "AF"), "466": ("Mali", "AF"),
    "478": ("Mauritania", "AF"), "480": ("Mauritius", "AF"),
    "504": ("Morocco", "AF"), "508": ("Mozambique", "AF"),
    "516": ("Namibia", "AF"), "562": ("Niger", "AF"),
    "566": ("Nigeria", "AF"), "646": ("Rwanda", "AF"),
    "686": ("Senegal", "AF"), "694": ("Sierra Leone", "AF"),
    "706": ("Somalia", "AF"), "710": ("South Africa", "AF"),
    "728": ("South Sudan", "AF"), "729": ("Sudan", "AF"),
    "748": ("eSwatini", "AF"), "834": ("Tanzania", "AF"),
    "768": ("Togo", "AF"), "788": ("Tunisia", "AF"),
    "800": ("Uganda", "AF"), "732": ("W. Sahara", "AF"),
    "894": ("Zambia", "AF"), "716": ("Zimbabwe", "AF"),
    # South Asia
    "004": ("Afghanistan", "SA"), "050": ("Bangladesh", "SA"),
    "064": ("Bhutan", "SA"), "356": ("India", "SA"),
    "462": ("Maldives", "SA"), "524": ("Nepal", "SA"),
    "586": ("Pakistan", "SA"), "144": ("Sri Lanka", "SA"),
    # East Asia
    "156": ("China", "EA"), "344": ("Hong Kong", "EA"),
    "392": ("Japan", "EA"), "408": ("North Korea", "EA"),
    "410": ("South Korea", "EA"), "446": ("Macau", "EA"),
    "496": ("Mongolia", "EA"), "158": ("Taiwan", "EA"),
    # Southeast Asia
    "096": ("Brunei", "SE"), "116": ("Cambodia", "SE"),
    "360": ("Indonesia", "SE"), "418": ("Laos", "SE"),
    "458": ("Malaysia", "SE"), "104": ("Myanmar", "SE"),
    "608": ("Philippines", "SE"), "702": ("Singapore", "SE"),
    "626": ("Timor-Leste", "SE"), "764": ("Thailand", "SE"),
    "704": ("Vietnam", "SE"),
    # Oceania
    "036": ("Australia", "OC"), "090": ("Solomon Islands", "OC"),
    "242": ("Fiji", "OC"), "540": ("New Caledonia", "OC"),
    "554": ("New Zealand", "OC"), "598": ("Papua New Guinea", "OC"),
    "882": ("Samoa", "OC"), "548": ("Vanuatu", "OC"),
    "583": ("Federated States of Micronesia", "OC"),
    # Antarctica
    "010": ("Antarctica", "AN"),
    "260": ("French Southern and Antarctic Lands", "AN"),
}

# DB-name override: TopoJSON calls something differently than our DB does.
DB_NAME_OVERRIDE = {
    "United States of America": "United States",
    "W. Sahara": "Western Sahara",
    "Solomon Is.": "Solomon Islands",
    "Bosnia and Herz.": "Bosnia and Herzegovina",
}

world = json.load(open('countries-110m.json'))
geoms = world['objects']['countries']['geometries']

# Verify coverage.
seen = {g.get('id') for g in geoms if g.get('id') is not None}
missing = seen - set(META.keys())
print('world-atlas countries:', len(geoms))
print('META entries:', len(META))
print('covered:', len(seen & set(META.keys())))
if missing:
    print('uncovered IDs:', sorted(missing))

countries = {}
for gid, (name, rc) in META.items():
    countries[gid] = {
        "name": name,
        "db_name": DB_NAME_OVERRIDE.get(name, name),
        "region_code": rc,
        "region": REGIONS.get(rc),
    }

out = {"regions": REGIONS, "countries": countries}
with open('countries-meta.json', 'w', encoding='utf-8') as fp:
    json.dump(out, fp, ensure_ascii=False, indent=0, separators=(',', ':'))
print('wrote countries-meta.json', len(countries), 'entries')
