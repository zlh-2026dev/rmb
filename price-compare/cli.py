#!/usr/bin/env python3
import argparse
import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.engine import SearchEngine
from core.cleaner import clean_and_deduplicate
from core.analyzer import compare_products
from core.visualizer import render_terminal_table, save_results


def _log(msg: str):
    print(msg, file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(
        description="电商商品价格自动化采集与对比工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python cli.py 手机                    # 搜索"手机"
  python cli.py 耳机 --max 30           # 每个平台最多30条
  python cli.py 键盘 -p jd,pdd          # 仅搜索京东和拼多多
  python cli.py 显示器 --output json    # 输出JSON格式
  python cli.py 笔记本电脑 -o ./results # 保存到指定目录
        """,
    )
    parser.add_argument("keyword", help="搜索关键词")
    parser.add_argument(
        "-p", "--platforms",
        default="jd,taobao,pdd",
        help="平台列表，逗号分隔 (默认: jd,taobao,pdd)",
    )
    parser.add_argument(
        "--max",
        type=int,
        default=20,
        help="每个平台最大采集数量 (默认: 20)",
    )
    parser.add_argument(
        "-o", "--output-dir",
        default="output",
        help="输出目录 (默认: output)",
    )
    parser.add_argument(
        "--output",
        choices=["table", "json"],
        default="table",
        help="输出格式 (默认: table)",
    )
    parser.add_argument(
        "--no-save",
        action="store_true",
        help="不保存结果文件",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="随机种子 (用于复现结果)",
    )

    args = parser.parse_args()

    if args.seed is not None:
        import random
        random.seed(args.seed)

    platforms = [p.strip() for p in args.platforms.split(",") if p.strip()]

    _log(f"\n🔍 正在搜索: {args.keyword}")
    _log(f"📡 目标平台: {', '.join(platforms)}")
    _log(f"⏳ 采集中...\n")

    engine = SearchEngine(platforms=platforms)
    results = engine.search_all(args.keyword, max_results_per_platform=args.max)

    _log(f"✅ 原始采集: {len(results)} 条")

    cleaned = clean_and_deduplicate(results)
    _log(f"🧹 清洗去重后: {len(cleaned)} 条")

    analyzed = compare_products(cleaned)

    if not args.no_save:
        json_path = save_results(analyzed, args.keyword, args.output_dir)
        _log(f"💾 结果已保存: {json_path}")

    if args.output == "json":
        from core.visualizer import render_html_chart_data
        data = render_html_chart_data(analyzed)
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(render_terminal_table(analyzed, args.keyword))

    return 0


if __name__ == "__main__":
    sys.exit(main())