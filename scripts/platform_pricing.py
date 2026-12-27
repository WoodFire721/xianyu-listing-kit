# -*- coding: utf-8 -*-
"""
多平台定价敲定工具（通用模型）

给定一个基础商品价（如闲鱼省内/省外价）与成本，按不同平台的佣金、包邮习惯、
客群与溢价特征，输出各平台建议标价、买家到手价、平台扣费与卖家净收估算。

用法:
    python platform_pricing.py --base 30 --cost 8 --ship 8 --report 多平台定价.md
    python platform_pricing.py --base 30 --cost 8 --ship 8 --platforms xianyu,taobao,pinduoduo

说明：佣金/费率为行业常见示例区间，非平台最新官方费率，请以各平台实际规则为准；
输出均为建议区间，不构成收益承诺。
"""
import argparse
import json

# 平台特征（示例区间，需按平台最新规则核实）
PLATFORMS = {
    "xianyu":     {"name": "闲鱼",       "fee": 0.00,  "markup": 1.00, "free_ship_bias": "多为运费实收", "note": "个人闲置/自销，可小刀，客单偏低，重实拍信任"},
    "taobao":     {"name": "淘宝",       "fee": 0.03,  "markup": 1.25, "free_ship_bias": "多包邮或满减", "note": "需店铺/信誉，搜索竞争，标题关键词与详情重要"},
    "pinduoduo":  {"name": "拼多多",     "fee": 0.02,  "markup": 0.90, "free_ship_bias": "普遍包邮",     "note": "低价走量，价格敏感，压价明显，适合大份/薄利"},
    "douyin":     {"name": "抖音小店",   "fee": 0.03,  "markup": 1.35, "free_ship_bias": "多包邮/达人佣", "note": "内容/直播驱动，需算达人佣金，客单可偏高"},
    "xiaohongshu":{"name": "小红书",     "fee": 0.05,  "markup": 1.50, "free_ship_bias": "多包邮",       "note": "种草/笔记引流，客群愿为品质付费，溢价空间大"},
}


def calc_platform(base, cost, ship, pkey, p):
    # 建议标价 = 基础价 × 平台溢价系数，取整
    tag = max(1, int(round(base * p["markup"])))
    free_ship = pkey in ("pinduoduo", "douyin", "xiaohongshu")
    buyer_pay = tag if free_ship else tag + ship
    fee = round(tag * p["fee"], 2)
    ship_cost = ship if free_ship else 0.0
    net = round(tag - fee - ship_cost - cost, 2)
    return {
        "platform": p["name"], "key": pkey,
        "建议标价": tag, "运费": "卖家承担" if free_ship else "买家承担",
        "买家到手": buyer_pay, "平台扣费估": fee, "卖家净收估": net,
        "包邮习惯": p["free_ship_bias"], "备注": p["note"],
    }


def build_report(rows, base, cost, ship):
    lines = [
        "# 多平台定价对比（建议区间，非收益承诺）", "",
        f"基准：基础商品价 {base} 元｜单份成本 {cost} 元｜单份运费 {ship} 元", "",
        "| 平台 | 建议标价 | 运费 | 买家到手 | 平台扣费(估) | 卖家净收(估) | 说明 |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        lines.append(
            f"| {r['platform']} | {r['建议标价']} 元 | {r['运费']} | {r['买家到手']} 元 | "
            f"{r['平台扣费估']} 元 | {r['卖家净收估']} 元 | {r['备注']} |"
        )
    lines += ["",
              "> 佣金/费率为行业示例区间，抖音/小红书若涉达人合作需另计达人佣金；",
              "> 请以各平台最新官方规则与自身成本核实；所有价格均为建议，不构成收益承诺。"]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", type=float, required=True, help="基础商品价（如闲鱼省内价）")
    ap.add_argument("--cost", type=float, default=0, help="单份成本（不含运费）")
    ap.add_argument("--ship", type=float, default=8, help="单份快递运费")
    ap.add_argument("--platforms", default=",".join(PLATFORMS), help="逗号分隔的平台 key")
    ap.add_argument("--report", help="输出 Markdown 报告路径；不填则打印 JSON")
    args = ap.parse_args()

    keys = [k.strip() for k in args.platforms.split(",") if k.strip() in PLATFORMS]
    rows = [calc_platform(args.base, args.cost, args.ship, k, PLATFORMS[k]) for k in keys]
    if args.report:
        with open(args.report, "w", encoding="utf-8") as f:
            f.write(build_report(rows, args.base, args.cost, args.ship))
        print("SAVED", args.report)
    else:
        print(json.dumps(rows, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
