"""
Curated list of news outlets and their public RSS feeds.

Notes
-----
* Only RSS is used by default. RSS is legal, stable, and sanctioned by the
  publishers. It is the correct foundation for an aggregator.
* ``country`` is where the outlet is primarily edited; ``language`` is the
  feed language. Both are used as filter dimensions in the UI.
* ``domain`` is the outlet's primary web domain. It is used by the frontend
  to fetch a favicon/logo via Google's S2 favicon service.
* Feed URLs change occasionally. If an outlet stops appearing, visit the
  publisher's RSS page and update the URL.
* When a publisher blocks direct RSS, we use the Google News RSS proxy,
  which is a stable, legal fallback that returns the same headline + URL
  shape as a native feed.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass(frozen=True)
class Feed:
    url: str
    category: str  # feed-provided category label (e.g. "World", "Business")


@dataclass(frozen=True)
class Outlet:
    id: str
    name: str
    country: str
    language: str
    political_lean: str
    domain: str           # e.g. "nytimes.com" — used for logo lookup
    feeds: List[Feed]


def _gnews(domain: str, lang: str = "en") -> Feed:
    """Build a Google News RSS proxy feed URL for a domain."""
    return Feed(
        f"https://news.google.com/rss/search?q=site:{domain}&hl={lang}",
        "Top",
    )


OUTLETS: List[Outlet] = [
    # ---------------- United Kingdom ----------------
    Outlet(
        id="bbc",
        name="BBC News",
        country="United Kingdom",
        language="en",
        political_lean="Centre",
        domain="bbc.co.uk",
        feeds=[
            Feed("https://feeds.bbci.co.uk/news/rss.xml", "Top"),
            Feed("https://feeds.bbci.co.uk/news/world/rss.xml", "World"),
            Feed("https://feeds.bbci.co.uk/news/business/rss.xml", "Business"),
            Feed("https://feeds.bbci.co.uk/news/politics/rss.xml", "Politics"),
            Feed("https://feeds.bbci.co.uk/news/technology/rss.xml", "Technology"),
            Feed("https://feeds.bbci.co.uk/news/science_and_environment/rss.xml", "Science"),
            Feed("https://feeds.bbci.co.uk/news/health/rss.xml", "Health"),
        ],
    ),
    Outlet(
        id="ft",
        name="Financial Times",
        country="United Kingdom",
        language="en",
        political_lean="Centre",
        domain="ft.com",
        feeds=[
            Feed("https://www.ft.com/world?format=rss", "World"),
            Feed("https://www.ft.com/companies?format=rss", "Business"),
            Feed("https://www.ft.com/markets?format=rss", "Markets"),
            Feed("https://www.ft.com/technology?format=rss", "Technology"),
            Feed("https://www.ft.com/opinion?format=rss", "Opinion"),
        ],
    ),
    Outlet(
        id="economist",
        name="The Economist",
        country="United Kingdom",
        language="en",
        political_lean="Centre",
        domain="economist.com",
        feeds=[
            Feed("https://www.economist.com/the-world-this-week/rss.xml", "Weekly"),
            Feed("https://www.economist.com/international/rss.xml", "International"),
            Feed("https://www.economist.com/business/rss.xml", "Business"),
            Feed("https://www.economist.com/finance-and-economics/rss.xml", "Finance"),
            Feed("https://www.economist.com/science-and-technology/rss.xml", "Science"),
        ],
    ),
    Outlet(
        id="guardian",
        name="The Guardian",
        country="United Kingdom",
        language="en",
        political_lean="Centre-Left",
        domain="theguardian.com",
        feeds=[
            Feed("https://www.theguardian.com/world/rss", "World"),
            Feed("https://www.theguardian.com/business/rss", "Business"),
            Feed("https://www.theguardian.com/politics/rss", "Politics"),
            Feed("https://www.theguardian.com/technology/rss", "Technology"),
        ],
    ),
    Outlet(
        id="reuters_world",
        name="Reuters",
        country="United Kingdom",
        language="en",
        political_lean="Centre",
        domain="reuters.com",
        feeds=[_gnews("reuters.com")],
    ),

    # ---------------- United States ----------------
    Outlet(
        id="nyt",
        name="The New York Times",
        country="United States",
        language="en",
        political_lean="Centre-Left",
        domain="nytimes.com",
        feeds=[
            Feed("https://rss.nytimes.com/services/xml/rss/nyt/HomePage.xml", "Top"),
            Feed("https://rss.nytimes.com/services/xml/rss/nyt/World.xml", "World"),
            Feed("https://rss.nytimes.com/services/xml/rss/nyt/Business.xml", "Business"),
            Feed("https://rss.nytimes.com/services/xml/rss/nyt/Politics.xml", "Politics"),
            Feed("https://rss.nytimes.com/services/xml/rss/nyt/Technology.xml", "Technology"),
            Feed("https://rss.nytimes.com/services/xml/rss/nyt/Science.xml", "Science"),
            Feed("https://rss.nytimes.com/services/xml/rss/nyt/Health.xml", "Health"),
        ],
    ),
    Outlet(
        id="wsj",
        name="The Wall Street Journal",
        country="United States",
        language="en",
        political_lean="Centre-Right",
        domain="wsj.com",
        feeds=[
            Feed("https://feeds.a.dj.com/rss/RSSWorldNews.xml", "World"),
            Feed("https://feeds.a.dj.com/rss/WSJcomUSBusiness.xml", "Business"),
            Feed("https://feeds.a.dj.com/rss/RSSMarketsMain.xml", "Markets"),
            Feed("https://feeds.a.dj.com/rss/RSSWSJD.xml", "Technology"),
            Feed("https://feeds.a.dj.com/rss/RSSOpinion.xml", "Opinion"),
        ],
    ),
    Outlet(
        id="barrons",
        name="Barron's",
        country="United States",
        language="en",
        political_lean="Centre-Right",
        domain="barrons.com",
        feeds=[_gnews("barrons.com")],
    ),
    Outlet(
        id="washingtonpost",
        name="The Washington Post",
        country="United States",
        language="en",
        political_lean="Centre-Left",
        domain="washingtonpost.com",
        feeds=[_gnews("washingtonpost.com")],
    ),
    Outlet(
        id="bloomberg",
        name="Bloomberg",
        country="United States",
        language="en",
        political_lean="Centre",
        domain="bloomberg.com",
        feeds=[_gnews("bloomberg.com")],
    ),
    Outlet(
        id="cnn",
        name="CNN",
        country="United States",
        language="en",
        political_lean="Centre-Left",
        domain="cnn.com",
        feeds=[
            Feed("http://rss.cnn.com/rss/cnn_topstories.rss", "Top"),
            Feed("http://rss.cnn.com/rss/cnn_world.rss", "World"),
            Feed("http://rss.cnn.com/rss/money_latest.rss", "Business"),
        ],
    ),
    Outlet(
        id="npr",
        name="NPR",
        country="United States",
        language="en",
        political_lean="Centre-Left",
        domain="npr.org",
        feeds=[
            Feed("https://feeds.npr.org/1001/rss.xml", "Top"),
            Feed("https://feeds.npr.org/1004/rss.xml", "World"),
            Feed("https://feeds.npr.org/1006/rss.xml", "Business"),
        ],
    ),
    Outlet(
        id="politico",
        name="Politico",
        country="United States",
        language="en",
        political_lean="Centre",
        domain="politico.com",
        feeds=[_gnews("politico.com")],
    ),
    Outlet(
        id="atlantic",
        name="The Atlantic",
        country="United States",
        language="en",
        political_lean="Centre-Left",
        domain="theatlantic.com",
        feeds=[_gnews("theatlantic.com")],
    ),
    Outlet(
        id="axios",
        name="Axios",
        country="United States",
        language="en",
        political_lean="Centre",
        domain="axios.com",
        feeds=[_gnews("axios.com")],
    ),
    Outlet(
        id="foxnews",
        name="Fox News",
        country="United States",
        language="en",
        political_lean="Right",
        domain="foxnews.com",
        feeds=[
            Feed("https://moxie.foxnews.com/google-publisher/latest.xml", "Top"),
            Feed("https://moxie.foxnews.com/google-publisher/world.xml", "World"),
            Feed("https://moxie.foxnews.com/google-publisher/politics.xml", "Politics"),
        ],
    ),

    # ---------------- South Korea ----------------
    Outlet(
        id="korea_herald",
        name="The Korea Herald",
        country="South Korea",
        language="en",
        political_lean="Centre",
        domain="koreaherald.com",
        feeds=[_gnews("koreaherald.com")],
    ),
    Outlet(
        id="korea_times",
        name="The Korea Times",
        country="South Korea",
        language="en",
        political_lean="Centre-Right",
        domain="koreatimes.co.kr",
        feeds=[_gnews("koreatimes.co.kr")],
    ),
    Outlet(
        id="chosun",
        name="Chosun Ilbo",
        country="South Korea",
        language="ko",
        political_lean="Right",
        domain="chosun.com",
        feeds=[_gnews("chosun.com", "ko")],
    ),
    Outlet(
        id="joongang",
        name="JoongAng Ilbo",
        country="South Korea",
        language="ko",
        political_lean="Centre-Right",
        domain="joongang.co.kr",
        feeds=[_gnews("joongang.co.kr", "ko")],
    ),
    Outlet(
        id="donga",
        name="Dong-A Ilbo",
        country="South Korea",
        language="ko",
        political_lean="Centre-Right",
        domain="donga.com",
        feeds=[_gnews("donga.com", "ko")],
    ),
    Outlet(
        id="hankyoreh",
        name="Hankyoreh",
        country="South Korea",
        language="ko",
        political_lean="Left",
        domain="hani.co.kr",
        feeds=[_gnews("hani.co.kr", "ko")],
    ),
    Outlet(
        id="kyunghyang",
        name="Kyunghyang Shinmun",
        country="South Korea",
        language="ko",
        political_lean="Centre-Left",
        domain="khan.co.kr",
        feeds=[_gnews("khan.co.kr", "ko")],
    ),
    Outlet(
        id="yonhap",
        name="Yonhap News Agency",
        country="South Korea",
        language="en",
        political_lean="Centre",
        domain="yna.co.kr",
        feeds=[_gnews("en.yna.co.kr")],
    ),

    # ---------------- Japan ----------------
    Outlet(
        id="nhk_jp",
        name="NHK",
        country="Japan",
        language="ja",
        political_lean="Centre",
        domain="nhk.or.jp",
        feeds=[
            Feed("https://www3.nhk.or.jp/rss/news/cat0.xml", "Top"),
            Feed("https://www3.nhk.or.jp/rss/news/cat6.xml", "International"),
            Feed("https://www3.nhk.or.jp/rss/news/cat5.xml", "Business"),
            Feed("https://www3.nhk.or.jp/rss/news/cat3.xml", "Science"),
        ],
    ),
    Outlet(
        id="nhk_en",
        name="NHK World (English)",
        country="Japan",
        language="en",
        political_lean="Centre",
        domain="nhk.or.jp",
        feeds=[_gnews("nhk.or.jp")],
    ),
    Outlet(
        id="asahi",
        name="Asahi Shimbun",
        country="Japan",
        language="ja",
        political_lean="Centre-Left",
        domain="asahi.com",
        feeds=[_gnews("asahi.com", "ja")],
    ),
    Outlet(
        id="yomiuri",
        name="Yomiuri Shimbun",
        country="Japan",
        language="ja",
        political_lean="Centre-Right",
        domain="yomiuri.co.jp",
        feeds=[_gnews("yomiuri.co.jp", "ja")],
    ),
    Outlet(
        id="mainichi",
        name="Mainichi Shimbun",
        country="Japan",
        language="ja",
        political_lean="Centre-Left",
        domain="mainichi.jp",
        feeds=[_gnews("mainichi.jp", "ja")],
    ),
    Outlet(
        id="nikkei",
        name="Nikkei",
        country="Japan",
        language="ja",
        political_lean="Centre",
        domain="nikkei.com",
        feeds=[_gnews("nikkei.com", "ja")],
    ),
    Outlet(
        id="japantimes",
        name="The Japan Times",
        country="Japan",
        language="en",
        political_lean="Centre",
        domain="japantimes.co.jp",
        feeds=[_gnews("japantimes.co.jp")],
    ),

    # ---------------- Greater China ----------------
    Outlet(
        id="cgtn",
        name="CGTN",
        country="China",
        language="en",
        political_lean="State-Aligned",
        domain="cgtn.com",
        feeds=[
            Feed("https://www.cgtn.com/subscribe/rss/section/world.xml", "World"),
            Feed("https://www.cgtn.com/subscribe/rss/section/china.xml", "China"),
            Feed("https://www.cgtn.com/subscribe/rss/section/business.xml", "Business"),
        ],
    ),
    Outlet(
        id="xinhua",
        name="Xinhua",
        country="China",
        language="en",
        political_lean="State-Aligned",
        domain="xinhuanet.com",
        feeds=[_gnews("xinhuanet.com")],
    ),
    Outlet(
        id="peoples_daily",
        name="People's Daily",
        country="China",
        language="en",
        political_lean="State-Aligned",
        domain="peopledaily.com.cn",
        feeds=[_gnews("peopledaily.com.cn")],
    ),
    Outlet(
        id="globaltimes",
        name="Global Times",
        country="China",
        language="en",
        political_lean="State-Aligned",
        domain="globaltimes.cn",
        feeds=[_gnews("globaltimes.cn")],
    ),
    Outlet(
        id="scmp",
        name="South China Morning Post",
        country="Hong Kong",
        language="en",
        political_lean="Centre",
        domain="scmp.com",
        feeds=[_gnews("scmp.com")],
    ),
    Outlet(
        id="hkfp",
        name="Hong Kong Free Press",
        country="Hong Kong",
        language="en",
        political_lean="Centre-Left",
        domain="hongkongfp.com",
        feeds=[_gnews("hongkongfp.com")],
    ),
    Outlet(
        id="mingpao",
        name="Ming Pao",
        country="Hong Kong",
        language="zh-HK",
        political_lean="Centre",
        domain="mingpao.com",
        feeds=[_gnews("mingpao.com", "zh-HK")],
    ),
    Outlet(
        id="taipeitimes",
        name="Taipei Times",
        country="Taiwan",
        language="en",
        political_lean="Centre-Left",
        domain="taipeitimes.com",
        feeds=[_gnews("taipeitimes.com")],
    ),
    Outlet(
        id="libertytimes",
        name="Liberty Times",
        country="Taiwan",
        language="zh-TW",
        political_lean="Centre-Left",
        domain="ltn.com.tw",
        feeds=[_gnews("ltn.com.tw", "zh-TW")],
    ),

    # ---------------- Europe (beyond UK) ----------------
    Outlet(
        id="dw",
        name="Deutsche Welle",
        country="Germany",
        language="en",
        political_lean="Centre",
        domain="dw.com",
        feeds=[
            Feed("https://rss.dw.com/rdf/rss-en-all", "Top"),
            Feed("https://rss.dw.com/rdf/rss-en-world", "World"),
        ],
    ),
    Outlet(
        id="spiegel",
        name="Der Spiegel",
        country="Germany",
        language="de",
        political_lean="Centre-Left",
        domain="spiegel.de",
        feeds=[
            Feed("https://www.spiegel.de/schlagzeilen/tops/index.rss", "Top"),
            Feed("https://www.spiegel.de/international/index.rss", "International"),
        ],
    ),
    Outlet(
        id="diewelt",
        name="Die Welt",
        country="Germany",
        language="de",
        political_lean="Centre-Right",
        domain="welt.de",
        feeds=[_gnews("welt.de", "de")],
    ),
    Outlet(
        id="france24",
        name="France 24",
        country="France",
        language="en",
        political_lean="Centre",
        domain="france24.com",
        feeds=[Feed("https://www.france24.com/en/rss", "Top")],
    ),
    Outlet(
        id="lemonde",
        name="Le Monde",
        country="France",
        language="fr",
        political_lean="Centre-Left",
        domain="lemonde.fr",
        feeds=[
            Feed("https://www.lemonde.fr/rss/une.xml", "Une"),
            Feed("https://www.lemonde.fr/international/rss_full.xml", "International"),
        ],
    ),
    Outlet(
        id="lefigaro",
        name="Le Figaro",
        country="France",
        language="fr",
        political_lean="Centre-Right",
        domain="lefigaro.fr",
        feeds=[_gnews("lefigaro.fr", "fr")],
    ),
    Outlet(
        id="repubblica",
        name="La Repubblica",
        country="Italy",
        language="it",
        political_lean="Centre-Left",
        domain="repubblica.it",
        feeds=[_gnews("repubblica.it", "it")],
    ),
    Outlet(
        id="corriere",
        name="Corriere della Sera",
        country="Italy",
        language="it",
        political_lean="Centre",
        domain="corriere.it",
        feeds=[_gnews("corriere.it", "it")],
    ),
    Outlet(
        id="elpais",
        name="El País",
        country="Spain",
        language="es",
        political_lean="Centre-Left",
        domain="elpais.com",
        feeds=[_gnews("elpais.com", "es")],
    ),
    Outlet(
        id="elmundo",
        name="El Mundo",
        country="Spain",
        language="es",
        political_lean="Centre-Right",
        domain="elmundo.es",
        feeds=[_gnews("elmundo.es", "es")],
    ),

    # ---------------- Middle East / India ----------------
    Outlet(
        id="aljazeera",
        name="Al Jazeera English",
        country="Qatar",
        language="en",
        political_lean="Centre-Left",
        domain="aljazeera.com",
        feeds=[Feed("https://www.aljazeera.com/xml/rss/all.xml", "Top")],
    ),
    Outlet(
        id="thehindu",
        name="The Hindu",
        country="India",
        language="en",
        political_lean="Centre",
        domain="thehindu.com",
        feeds=[
            Feed("https://www.thehindu.com/news/national/feeder/default.rss", "National"),
            Feed("https://www.thehindu.com/news/international/feeder/default.rss", "International"),
            Feed("https://www.thehindu.com/business/feeder/default.rss", "Business"),
        ],
    ),
]


def outlet_by_id(oid):
    return next((o for o in OUTLETS if o.id == oid), None)
