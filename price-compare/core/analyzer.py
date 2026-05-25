import statistics
from typing import List, Dict, Optional
from .scrapers.base import Product, PLATFORM_CONFIG


def compute_stats(products: List[Product]) -> Dict:
    if not products:
        return {
            "count": 0,
            "min_price": 0,
            "max_price": 0,
            "mean_price": 0,
            "median_price": 0,
            "std_price": 0,
        }

    prices = [p.price for p in products]
    return {
        "count": len(products),
        "min_price": min(prices),
        "max_price": max(prices),
        "mean_price": round(statistics.mean(prices), 2),
        "median_price": round(statistics.median(prices), 2),
        "std_price": round(statistics.stdev(prices), 2) if len(prices) > 1 else 0,
    }


def compute_score(product: Product, all_products: List[Product]) -> float:
    prices = [p.price for p in all_products]
    ratings = [p.shop_rating for p in all_products]
    sales = [p.sales_count for p in all_products]

    if not prices or not ratings or not sales:
        return 0.0

    min_price = min(prices)
    max_price = max(prices)
    min_rating = min(ratings)
    max_rating = max(ratings)
    min_sales = min(sales)
    max_sales = max(sales)

    price_range = max_price - min_price if max_price != min_price else 1
    rating_range = max_rating - min_rating if max_rating != min_rating else 1
    sales_range = max_sales - min_sales if max_sales != min_sales else 1

    price_score = (max_price - product.price) / price_range
    rating_score = (product.shop_rating - min_rating) / rating_range
    sales_score = (product.sales_count - min_sales) / sales_range

    discount_score = 0.0
    if product.original_price > 0:
        discount_ratio = 1 - product.price / product.original_price
        discount_score = min(discount_ratio / 0.3, 1.0)

    score = (
        price_score * 0.35
        + rating_score * 0.25
        + sales_score * 0.15
        + discount_score * 0.15
        + (0.10 if "自营" in product.tags else 0)
    )
    return round(score * 100, 1)


def tag_value(product: Product) -> str:
    if product.score >= 80:
        return "强烈推荐"
    elif product.score >= 65:
        return "推荐"
    elif product.score >= 50:
        return "可以考虑"
    else:
        return "一般"


def compare_products(products: List[Product]) -> List[Product]:
    for p in products:
        p.score = compute_score(p, products)
    return products


def platform_breakdown(products: List[Product]) -> List[Dict]:
    breakdown: Dict[str, Dict] = {}
    for p in products:
        key = p.platform
        if key not in breakdown:
            breakdown[key] = {
                "platform": key,
                "platform_name": PLATFORM_CONFIG.get(key, {}).get("name", key),
                "count": 0,
                "min_price": float("inf"),
                "avg_price": 0,
                "total_price": 0,
            }
        entry = breakdown[key]
        entry["count"] += 1
        entry["min_price"] = min(entry["min_price"], p.price)
        entry["total_price"] += p.price

    for entry in breakdown.values():
        if entry["count"] > 0:
            entry["avg_price"] = round(entry["total_price"] / entry["count"], 2)
        if entry["min_price"] == float("inf"):
            entry["min_price"] = 0
        del entry["total_price"]

    return sorted(breakdown.values(), key=lambda x: x["min_price"])


def price_distribution(products: List[Product], bins: int = 10) -> List[Dict]:
    if not products:
        return []
    prices = sorted([p.price for p in products])
    min_p, max_p = prices[0], prices[-1]
    if min_p == max_p:
        return [{"range": f"{min_p:.0f}", "count": len(products)}]

    step = (max_p - min_p) / bins
    distribution = []
    for i in range(bins):
        low = min_p + step * i
        high = min_p + step * (i + 1)
        count = sum(1 for p in prices if low <= p < high)
        if i == bins - 1:
            count = sum(1 for p in prices if low <= p <= high)
        distribution.append({
            "range": f"{low:.0f}-{high:.0f}",
            "count": count,
        })
    return distribution