import json
import os
from typing import List, Dict
from .scrapers.base import Product, PLATFORM_CONFIG
from .analyzer import compute_stats, platform_breakdown, price_distribution, tag_value


def _format_price(p: float) -> str:
    if p >= 10000:
        return f"{p/10000:.1f}万"
    elif p >= 1000:
        return f"{p:.0f}"
    else:
        return f"{p:.2f}"


def render_terminal_table(products: List[Product], keyword: str) -> str:
    lines = []
    stats = compute_stats(products)

    lines.append("")
    lines.append(f"  ╔{'═' * 70}╗")
    lines.append(f"  ║  电商价格对比报告 ─ {keyword}{' ' * (53 - len(keyword))}║")
    lines.append(f"  ╠{'═' * 70}╣")
    lines.append(f"  ║  共采集 {stats['count']} 条 | 最低 ¥{stats['min_price']:.2f} | 最高 ¥{stats['max_price']:.2f} | 均价 ¥{stats['mean_price']:.2f}{' ' * (36 - len(str(stats['count'])))}║")
    lines.append(f"  ╠{'═' * 70}╣")

    header = f"  ║ {'序号':<4} {'平台':<5} {'商品名称':<18} {'价格':<10} {'原价':<10} {'销量':<6} {'评分':<4} ║"
    lines.append(header)
    lines.append(f"  ╠{'═' * 70}╣")

    for idx, p in enumerate(products[:30], 1):
        platform_name = PLATFORM_CONFIG.get(p.platform, {}).get("name", p.platform)
        name = p.name[:16] + ".." if len(p.name) > 16 else p.name
        sales = _format_price(p.sales_count)
        tag = tag_value(p)
        tag_mark = {"强烈推荐": "★", "推荐": "☆", "可以考虑": "○", "一般": " "}.get(tag, " ")
        lines.append(
            f"  ║ {idx:<4} {platform_name:<5} {name:<18} ¥{p.price:<9.2f} ¥{p.original_price:<9.2f} {sales:<6} {p.shop_rating:<4.1f} {tag_mark}║"
        )

    lines.append(f"  ╚{'═' * 70}╝")
    lines.append("")

    lines.append("  📊 平台对比:")
    pb = platform_breakdown(products)
    for entry in pb:
        lines.append(
            f"     {entry['platform_name']:<6} {entry['count']}件 | 最低¥{entry['min_price']:.2f} | 均价¥{entry['avg_price']:.2f}"
        )

    lines.append("")
    lines.append("  🏆 性价比推荐 (Top 5):")
    top5 = [p for p in products if p.score > 0][:5]
    for idx, p in enumerate(top5, 1):
        platform_name = PLATFORM_CONFIG.get(p.platform, {}).get("name", p.platform)
        discount = ""
        if p.original_price > p.price:
            discount = f" 省¥{p.original_price - p.price:.0f}"
        lines.append(
            f"     {idx}. [{platform_name}] {p.name[:30]}  ¥{p.price:.2f}{discount}  评分{p.score} {tag_value(p)}"
        )

    lines.append("")
    return "\n".join(lines)


def render_html_chart_data(products: List[Product]) -> Dict:
    stats = compute_stats(products)
    pb = platform_breakdown(products)
    dist = price_distribution(products, bins=12)
    top5 = sorted(products, key=lambda x: x.score, reverse=True)[:5]

    products_data = []
    for p in products:
        products_data.append({
            "platform": p.platform,
            "platform_name": PLATFORM_CONFIG.get(p.platform, {}).get("name", p.platform),
            "platform_color": PLATFORM_CONFIG.get(p.platform, {}).get("color", "#333"),
            "name": p.name,
            "price": p.price,
            "original_price": p.original_price,
            "sales_count": p.sales_count,
            "shop_name": p.shop_name,
            "shop_rating": p.shop_rating,
            "url": p.url,
            "comments_count": p.comments_count,
            "shipping": p.shipping,
            "tags": p.tags,
            "score": p.score,
            "recommendation": tag_value(p),
        })

    return {
        "keyword": products[0].keyword if products else "",
        "stats": stats,
        "platform_breakdown": pb,
        "price_distribution": dist,
        "top_recommendations": [
            {
                "name": p.name,
                "platform": PLATFORM_CONFIG.get(p.platform, {}).get("name", p.platform),
                "price": p.price,
                "score": p.score,
                "recommendation": tag_value(p),
                "tags": p.tags,
            }
            for p in top5
        ],
        "products": products_data,
    }


def save_results(products: List[Product], keyword: str, output_dir: str = "output") -> str:
    os.makedirs(output_dir, exist_ok=True)
    data = render_html_chart_data(products)

    json_path = os.path.join(output_dir, f"{keyword}_results.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    csv_path = os.path.join(output_dir, f"{keyword}_results.csv")
    with open(csv_path, "w", encoding="utf-8") as f:
        f.write("平台,商品名称,价格,原价,销量,店铺,评分,推荐度,标签\n")
        for p in products:
            platform_name = PLATFORM_CONFIG.get(p.platform, {}).get("name", p.platform)
            f.write(
                f"{platform_name},{p.name},{p.price},{p.original_price},"
                f"{p.sales_count},{p.shop_name},{p.shop_rating},"
                f"{tag_value(p)},{'|'.join(p.tags)}\n"
            )

    return json_path