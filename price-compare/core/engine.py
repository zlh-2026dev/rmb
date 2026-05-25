import concurrent.futures
from typing import List, Dict, Optional
from .scrapers.simulator import SimulatedScraper
from .scrapers.base import Product, PLATFORM_CONFIG


class SearchEngine:
    def __init__(self, platforms: Optional[List[str]] = None, max_workers: int = 5):
        self.platforms = platforms or list(PLATFORM_CONFIG.keys())
        self.max_workers = max_workers
        self._scrapers: Dict[str, SimulatedScraper] = {}

    def _get_scraper(self, platform: str) -> SimulatedScraper:
        if platform not in self._scrapers:
            self._scrapers[platform] = SimulatedScraper(platform)
        return self._scrapers[platform]

    def search_platform(self, platform: str, keyword: str, max_results: int = 20) -> List[Product]:
        scraper = self._get_scraper(platform)
        return scraper.search(keyword, max_results=max_results)

    def search_all(self, keyword: str, max_results_per_platform: int = 20) -> List[Product]:
        results: List[Product] = []

        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_map = {}
            for platform in self.platforms:
                future = executor.submit(
                    self.search_platform, platform, keyword, max_results_per_platform
                )
                future_map[future] = platform

            for future in concurrent.futures.as_completed(future_map):
                platform = future_map[future]
                try:
                    platform_results = future.result()
                    results.extend(platform_results)
                except Exception as e:
                    print(f"[警告] {platform} 采集异常: {e}")

        return results

    def get_platform_info(self) -> List[Dict]:
        return [
            {
                "key": key,
                "name": cfg["name"],
                "color": cfg["color"],
            }
            for key, cfg in PLATFORM_CONFIG.items()
            if key in self.platforms
        ]