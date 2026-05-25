import random
import hashlib
import time
from typing import List, Dict, Optional
from dataclasses import dataclass, field, asdict


@dataclass
class Product:
    platform: str
    name: str
    price: float
    original_price: float
    sales_count: int
    shop_name: str
    shop_rating: float
    url: str
    image_url: str = ""
    comments_count: int = 0
    shipping: str = "包邮"
    tags: List[str] = field(default_factory=list)
    keyword: str = ""
    score: float = 0.0

    def to_dict(self) -> dict:
        return asdict(self)

    def __hash__(self):
        return hash((self.platform, self.name, self.shop_name, self.price))


PLATFORM_CONFIG = {
    "jd": {
        "name": "京东",
        "base_url": "https://search.jd.com/Search?keyword=",
        "color": "#e4393c",
        "shops": ["京东自营", "XX旗舰店", "XX专卖店", "XX数码专营店"],
        "price_multiplier": (0.95, 1.30),
    },
    "taobao": {
        "name": "淘宝",
        "base_url": "https://s.taobao.com/search?q=",
        "color": "#ff5000",
        "shops": ["XX旗舰店", "XX专营店", "XX小店", "XX全球购"],
        "price_multiplier": (0.85, 1.15),
    },
    "pdd": {
        "name": "拼多多",
        "base_url": "https://mobile.yangkeduo.com/search_result.html?search_key=",
        "color": "#e02e24",
        "shops": ["XX官方旗舰店", "XX折扣店", "XX工厂店", "XX优选店"],
        "price_multiplier": (0.70, 1.05),
    },
}


class BaseScraper:
    platform_key: str = "base"

    def __init__(self):
        self.config = PLATFORM_CONFIG.get(self.platform_key, {})

    def search(self, keyword: str, max_results: int = 20) -> List[Product]:
        raise NotImplementedError

    def _generate_url(self, keyword: str) -> str:
        base = self.config.get("base_url", "")
        return f"{base}{keyword}"

    def _generate_product_id(self, keyword: str, index: int) -> str:
        seed = f"{self.platform_key}_{keyword}_{index}_{time.time()}"
        return hashlib.md5(seed.encode()).hexdigest()[:16]

    def _random_rating(self) -> float:
        return round(random.uniform(4.2, 5.0), 1)

    def _random_sales(self) -> int:
        weights = [0.3, 0.3, 0.2, 0.15, 0.05]
        ranges = [
            (100, 500),
            (500, 2000),
            (2000, 8000),
            (8000, 30000),
            (30000, 100000),
        ]
        r = random.choices(ranges, weights=weights, k=1)[0]
        return random.randint(r[0], r[1])