# -*- coding: utf-8 -*-
"""
行情价 → 闲鱼零售价 定价计算器（可复用）

用途：把药材/农产品的大货批发价（元/公斤），按份量、损耗、零售溢价倍数，
换算成闲鱼小份零售的建议商品价，并给出省内/省外、运费与三套包邮方案对比。

用法示例：
    python pricing_calculator.py \
        --wholesale 2.5 --weight-kg 2.5 --multiplier 5 \
        --province-shipping 8 --near-shipping 12 --far-shipping 16 \
        --self-picked --report 定价测算.md

说明：所有输出均为「建议区间」，不构成收益承诺；行情会波动，定价前请复核最新报价。
"""
import argparse
import json

# 常见快递分档默认参考（元，2.5kg 干货压实后），请按实际网点报价替换
DEFAULT_SHIPPING = {"省内": 8, "省外近/中部": 12, "省外较远": 16, "省外偏远": 24}


def calc(wholesale, weight_kg, multiplier, province, near, far, remote,
         self_picked, loss_ratio, rounding):
    # ① 市场价值锚点：大货净货价 × 份量，再按损耗折算
    #    售价锚定「市场行情价值」而非自己的成本：自采只意味着利润空间更大，不代表卖得更便宜
    market_base = wholesale * weight_kg / max(0.05, 1 - loss_ratio)
    # ② 自己的原料成本（仅供测算利润空间，不参与定价）
    raw_cost = 0.0 if self_picked else wholesale * weight_kg
    # ③ 零售溢价倍数（大货→小份零售常见 3–8 倍）
    mid = market_base * multiplier
    low, high = mid * 0.85, mid * 1.25
    # ④ 保底：小份零售需覆盖分拣/包装/人工
    floor = max(low, 15.0)
    low = round_to(floor, rounding)
    high = round_to(max(high, floor + rounding * 2), rounding)
    suggest = round_to((low + high) / 2, rounding)
    # 省外通常比省内略高，用于覆盖沟通与时间成本
    in_province = suggest
    out_province = round_to(suggest * 1.12, rounding)
    return {
        "市场价值锚点(元)": round(market_base, 2),
        "自身原料成本(元)": round(raw_cost, 2),
        "建议零售区间(元)": [low, high],
        "建议商品价·省内(元)": in_province,
        "建议商品价·省外(元)": out_province,
        "运费参考(元)": {"省内": province, "省外近/中部": near,
                       "省外较远": far, "省外偏远": remote},
    }


def round_to(x, step):
    return int(round(x / step) * step)


def build_report(r, cfg):
    sp = r["运费参考(元)"]
    ip, op = r["建议商品价·省内(元)"], r["建议商品价·省外(元)"]
    lines = [
        "# 定价测算报告（建议区间，非收益承诺）", "",
        "## 输入参数",
        f"- 大货批发净货价：{cfg['wholesale']} 元/公斤",
        f"- 每份重量：{cfg['weight_kg']} kg（约 {cfg['weight_kg'] * 2:.1f} 斤）",
        f"- 零售溢价倍数：{cfg['multiplier']} 倍（药材/农产品大货→小份常见 3–8 倍）",
        f"- 自采自晒：{'是（原料成本近似 0）' if cfg['self_picked'] else '否（按行情价计原料）'}",
        f"- 晒干/处理损耗率：{int(cfg['loss_ratio'] * 100)}%",
        "", "## 测算结果",
        f"- 市场价值锚点（行情价×份量÷(1-损耗)）：{r['市场价值锚点(元)']} 元",
        f"- 自身原料成本：{r['自身原料成本(元)']} 元（自采则近似 0，利润空间更大）",
        f"- 建议零售区间：{r['建议零售区间(元)'][0]}–{r['建议零售区间(元)'][1]} 元",
        "", "## 建议售价（商品价，不含运费）",
        f"- 省内：{ip} 元/份（约 {ip / cfg['weight_kg'] / 2:.1f} 元/斤）",
        f"- 省外：{op} 元/份（约 {op / cfg['weight_kg'] / 2:.1f} 元/斤）",
        "", "## 运费分档参考（请按实际网点报价核实）",
        f"- 省内约 {sp['省内']} 元｜省外近/中部约 {sp['省外近/中部']} 元｜"
        f"省外较远约 {sp['省外较远']} 元｜偏远约 {sp['省外偏远']} 元",
        "", "## 三套方案对比（买家实付估算）",
        "| 方案 | 省内实付 | 省外近/中部实付 | 说明 |",
        "|---|---|---|---|",
        f"| A 不包邮·运费实收 | {ip + sp['省内']} | {op + sp['省外近/中部']} | 新卖家最稳，不垫运费 |",
        f"| B 省内包邮 | {round_to(ip * 1.2, cfg['rounding'])} | {op + sp['省外近/中部']} | 省内一口价含邮，促进成交 |",
        f"| C 满2份包邮 | 2×{ip} 包邮 | 2×{op} 补差 | 拉高客单、摊薄运费 |",
        "", "> 提醒：干货多为抛货，快递可能按体积重计费，发货前压实装袋并试算；",
        "> 行情会波动，定价前请复核最新药材市场/产地报价；本表不构成收益承诺。",
    ]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wholesale", type=float, required=True, help="大货净货价 元/kg")
    ap.add_argument("--weight-kg", type=float, default=2.5, help="每份重量 kg")
    ap.add_argument("--multiplier", type=float, default=5, help="零售溢价倍数 3~8")
    ap.add_argument("--province-shipping", type=float, default=DEFAULT_SHIPPING["省内"])
    ap.add_argument("--near-shipping", type=float, default=DEFAULT_SHIPPING["省外近/中部"])
    ap.add_argument("--far-shipping", type=float, default=DEFAULT_SHIPPING["省外较远"])
    ap.add_argument("--remote-shipping", type=float, default=DEFAULT_SHIPPING["省外偏远"])
    ap.add_argument("--self-picked", action="store_true", help="自采自晒，原料成本近似 0")
    ap.add_argument("--loss-ratio", type=float, default=0.0, help="处理损耗率 0~0.9，如鲜果晒干填 0.7")
    ap.add_argument("--rounding", type=int, default=1, help="价格取整步长，如 1 或 2")
    ap.add_argument("--report", help="输出 Markdown 报告路径；不填则打印 JSON")
    args = ap.parse_args()

    cfg = vars(args)
    r = calc(args.wholesale, args.weight_kg, args.multiplier,
             args.province_shipping, args.near_shipping, args.far_shipping,
             args.remote_shipping, args.self_picked, args.loss_ratio, args.rounding)
    if args.report:
        with open(args.report, "w", encoding="utf-8") as f:
            f.write(build_report(r, cfg))
        print("SAVED", args.report)
    else:
        print(json.dumps(r, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
