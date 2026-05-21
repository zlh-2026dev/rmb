import re
from typing import List
from difflib import SequenceMatcher
from .scrapers.base import Product


def _normalize_name(name: str) -> str:
    name = name.strip()
    name = re.sub(r"\s+", " ", name)
    name = re.sub(r"[（(].*?[)）]", "", name)
    name = re.sub(r"【.*?】", "", name)
    name = re.sub(r"\[.*?\]", "", name)
    name = re.sub(r"买\d+免\d+", "", name)
    name = re.sub(r"满\d+减\d+", "", name)
    return name.strip()


def _is_similar(a: str, b: str, threshold: float = 0.85) -> bool:
    return SequenceMatcher(None, a, b).ratio() >= threshold


def clean_and_deduplicate(products: List[Product], similarity_threshold: float = 0.85) -> List[Product]:
    cleaned = []
    for p in products:
        p.name = _normalize_name(p.name)
        if p.price <= 0:
            continue
        cleaned.append(p)

    seen: List[Product] = []
    for p in cleaned:
        is_dup = False
        for s in seen:
            if (s.platform == p.platform
                    and s.shop_name == p.shop_name
                    and _is_similar(s.name, p.name, similarity_threshold)):
                if p.sales_count > s.sales_count:
                    seen.remove(s)
                    seen.append(p)
                is_dup = True
                break
        if not is_dup:
            seen.append(p)

    seen.sort(key=lambda x: x.price)
    return seen