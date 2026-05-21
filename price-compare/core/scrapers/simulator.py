import random
import math
from typing import List, Dict
from .base import BaseScraper, Product, PLATFORM_CONFIG

PRODUCT_CATALOG: Dict[str, List[Dict]] = {
    "手机": [
        {"name": "iPhone 15 Pro Max", "base_price": 8999, "variants": ["128GB", "256GB", "512GB", "1TB"]},
        {"name": "iPhone 15 Pro", "base_price": 7999, "variants": ["128GB", "256GB", "512GB"]},
        {"name": "iPhone 15", "base_price": 5999, "variants": ["128GB", "256GB"]},
        {"name": "华为 Mate 60 Pro", "base_price": 6999, "variants": ["256GB", "512GB", "1TB"]},
        {"name": "华为 Mate 60", "base_price": 5499, "variants": ["256GB", "512GB"]},
        {"name": "华为 P70 Pro", "base_price": 6499, "variants": ["256GB", "512GB"]},
        {"name": "小米 14 Pro", "base_price": 4999, "variants": ["256GB", "512GB"]},
        {"name": "小米 14", "base_price": 3999, "variants": ["128GB", "256GB"]},
        {"name": "OPPO Find X7", "base_price": 4599, "variants": ["256GB"]},
        {"name": "vivo X100 Pro", "base_price": 4999, "variants": ["256GB", "512GB"]},
        {"name": "三星 Galaxy S24 Ultra", "base_price": 9699, "variants": ["256GB", "512GB"]},
        {"name": "一加 12", "base_price": 4299, "variants": ["256GB"]},
        {"name": "真我 GT5 Pro", "base_price": 3299, "variants": ["256GB"]},
        {"name": "红米 K70 Pro", "base_price": 2999, "variants": ["256GB"]},
        {"name": "荣耀 Magic6 Pro", "base_price": 5699, "variants": ["256GB", "512GB"]},
    ],
    "笔记本电脑": [
        {"name": "MacBook Pro 14 M3", "base_price": 12999, "variants": ["16GB", "32GB"]},
        {"name": "MacBook Air 15 M3", "base_price": 10499, "variants": ["8GB", "16GB"]},
        {"name": "ThinkPad X1 Carbon", "base_price": 9999, "variants": ["16GB"]},
        {"name": "华为 MateBook X Pro", "base_price": 8999, "variants": ["16GB", "32GB"]},
        {"name": "小米笔记本 Pro", "base_price": 6499, "variants": ["16GB"]},
        {"name": "联想小新 Pro 16", "base_price": 5499, "variants": ["16GB", "32GB"]},
        {"name": "戴尔 XPS 15", "base_price": 11999, "variants": ["16GB"]},
        {"name": "华硕灵耀 14", "base_price": 6999, "variants": ["16GB"]},
        {"name": "惠普战 66", "base_price": 4499, "variants": ["16GB"]},
        {"name": "ROG 魔霸新锐", "base_price": 9999, "variants": ["16GB"]},
    ],
    "耳机": [
        {"name": "AirPods Pro 2", "base_price": 1899, "variants": ["标准版"]},
        {"name": "AirPods 3", "base_price": 1349, "variants": ["标准版"]},
        {"name": "华为 FreeBuds Pro 3", "base_price": 1499, "variants": ["标准版"]},
        {"name": "索尼 WF-1000XM5", "base_price": 1999, "variants": ["标准版"]},
        {"name": "小米 Buds 4 Pro", "base_price": 999, "variants": ["标准版"]},
        {"name": "Bose QC Ultra", "base_price": 2299, "variants": ["标准版"]},
        {"name": "森海塞尔 Momentum 4", "base_price": 2599, "variants": ["标准版"]},
        {"name": "漫步者 NeoBuds Pro 2", "base_price": 899, "variants": ["标准版"]},
        {"name": "OPPO Enco X2", "base_price": 899, "variants": ["标准版"]},
        {"name": "三星 Galaxy Buds 2 Pro", "base_price": 1299, "variants": ["标准版"]},
        {"name": "Beats Studio Buds+", "base_price": 1349, "variants": ["标准版"]},
    ],
    "显示器": [
        {"name": "戴尔 U2723QE 4K", "base_price": 3999, "variants": ["27寸"]},
        {"name": "LG 27GP950 4K 144Hz", "base_price": 5499, "variants": ["27寸"]},
        {"name": "华硕 ROG PG27UQ", "base_price": 7999, "variants": ["27寸"]},
        {"name": "三星 Odyssey G8", "base_price": 6999, "variants": ["34寸"]},
        {"name": "AOC U27N3C 4K", "base_price": 2299, "variants": ["27寸"]},
        {"name": "小米显示器 27寸 4K", "base_price": 1799, "variants": ["27寸"]},
        {"name": "飞利浦 279C9 4K", "base_price": 2599, "variants": ["27寸"]},
        {"name": "明基 PD2705U", "base_price": 3499, "variants": ["27寸"]},
        {"name": "红米 27寸 2K 165Hz", "base_price": 999, "variants": ["27寸"]},
    ],
    "键盘": [
        {"name": "Logitech MX Keys", "base_price": 899, "variants": ["标准版"]},
        {"name": "Cherry MX 3.0S", "base_price": 699, "variants": ["红轴", "茶轴", "青轴"]},
        {"name": "Keychron K8 Pro", "base_price": 599, "variants": ["红轴", "茶轴"]},
        {"name": "罗技 G913 TKL", "base_price": 1299, "variants": ["标准版"]},
        {"name": "雷蛇 BlackWidow V4", "base_price": 999, "variants": ["绿轴", "黄轴"]},
        {"name": "达尔优 A98", "base_price": 599, "variants": ["天空轴"]},
        {"name": "珂芝 K75", "base_price": 399, "variants": ["快银轴"]},
        {"name": "VGN N75 Pro", "base_price": 199, "variants": ["蒸汽波轴"]},
        {"name": "NuPhy Air75", "base_price": 799, "variants": ["矮红轴"]},
        {"name": "HHKB Professional", "base_price": 1899, "variants": ["标准版"]},
    ],
    "相机": [
        {"name": "索尼 A7M4", "base_price": 16499, "variants": ["机身"]},
        {"name": "佳能 R6 Mark II", "base_price": 15499, "variants": ["机身"]},
        {"name": "尼康 Z8", "base_price": 27999, "variants": ["机身"]},
        {"name": "富士 X-T5", "base_price": 11999, "variants": ["机身"]},
        {"name": "索尼 ZV-E10", "base_price": 4999, "variants": ["机身"]},
        {"name": "佳能 EOS R8", "base_price": 9999, "variants": ["机身"]},
        {"name": "大疆 Pocket 3", "base_price": 3499, "variants": ["标准版"]},
        {"name": "GoPro Hero 12", "base_price": 3199, "variants": ["标准版"]},
    ],
}

DEFAULT_CATALOG: List[Dict] = [
    {"name": "XX品牌 {keyword}", "base_price": 500, "variants": ["标准版", "升级版"]},
    {"name": "{keyword} 经典款", "base_price": 300, "variants": ["标准版"]},
    {"name": "{keyword} 旗舰版", "base_price": 800, "variants": ["标准版"]},
    {"name": "新款 {keyword}", "base_price": 450, "variants": ["标准版"]},
    {"name": "{keyword} Pro", "base_price": 650, "variants": ["标准版"]},
    {"name": "{keyword} Lite", "base_price": 200, "variants": ["标准版"]},
    {"name": "{keyword} MAX", "base_price": 900, "variants": ["标准版"]},
    {"name": "进口 {keyword}", "base_price": 1200, "variants": ["标准版"]},
]


def _get_catalog_for_keyword(keyword: str) -> List[Dict]:
    for cat_key, products in PRODUCT_CATALOG.items():
        if cat_key in keyword or keyword in cat_key:
            return products
    result = []
    for item in DEFAULT_CATALOG:
        result.append({
            "name": item["name"].format(keyword=keyword),
            "base_price": item["base_price"] + random.randint(-50, 150),
            "variants": item["variants"],
        })
    return result


class SimulatedScraper(BaseScraper):
    def __init__(self, platform_key: str):
        super().__init__()
        self.platform_key = platform_key
        self.config = PLATFORM_CONFIG.get(platform_key, {})

    def search(self, keyword: str, max_results: int = 20) -> List[Product]:
        catalog = _get_catalog_for_keyword(keyword)
        products = []
        mult_min, mult_max = self.config.get("price_multiplier", (0.85, 1.15))
        shops = self.config.get("shops", ["XX旗舰店"])

        for i, item in enumerate(catalog):
            if len(products) >= max_results:
                break
            variant = random.choice(item["variants"])
            base_price = item["base_price"]
            shop_name = random.choice(shops).replace("XX", item["name"].split(" ")[0][:2])

            multiplier = random.uniform(mult_min, mult_max)
            if self.platform_key == "pdd":
                multiplier *= random.uniform(0.85, 0.98)

            price = round(base_price * multiplier, 2)
            original_price = round(base_price * random.uniform(1.02, 1.20), 2)
            original_price = max(original_price, price + random.uniform(50, 500))

            rating = self._random_rating()
            if self.platform_key == "pdd":
                rating = round(rating * random.uniform(0.93, 0.99), 1)
            if self.platform_key == "jd":
                rating = round(min(rating + 0.1, 5.0), 1)

            sales = self._random_sales()
            comments = int(sales * random.uniform(0.05, 0.15))

            name = f"{item['name']} {variant}" if variant != "标准版" else item["name"]

            tags = []
            if "自营" in shop_name:
                tags.append("自营")
            if rating >= 4.9:
                tags.append("服务好")
            if sales > 10000:
                tags.append("热销")
            if price / original_price < 0.85:
                tags.append(f"降价{int((1 - price / original_price) * 100)}%")
            if "旗舰店" in shop_name:
                tags.append("官方")

            prod = Product(
                platform=self.platform_key,
                name=name,
                price=price,
                original_price=round(original_price, 2),
                sales_count=sales,
                shop_name=shop_name,
                shop_rating=rating,
                url=self._generate_url(keyword),
                comments_count=comments,
                shipping="包邮" if price > 50 else f"运费{random.choice([5, 8, 10])}元",
                tags=tags[:3],
                keyword=keyword,
            )
            products.append(prod)

        random.shuffle(products)
        return products