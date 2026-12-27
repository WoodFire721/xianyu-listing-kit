# xianyu-listing-kit｜通用多平台上架包生成器

通过**多轮问答**，把「真实实拍 + 一句话卖点」打磨成一套可直接发布到闲鱼 / 淘宝 / 拼多多 / 抖音 / 小红书的商品包：

- 💬 **多轮对话**：分轮澄清定位、发货地、平台、价格、配图，边做边确认，按反馈局部迭代
- 📍 **位置核价**：按发货地核定省内 / 省外近 / 省外远 / 偏远运费分档与价格
- 📊 **行情定价**：查药材/农产品市场行情 → 换算小份零售价，给出省内/省外建议价
- 🏪 **多平台敲价**：为不同平台分别算佣金、包邮、净收与建议标价
- 📝 **两份文档**：商家自用定价表 + 客户可见文案（按平台产出对应风格）
- 🖼️ **真实配图**：基于自己的实拍做调色、排版、卖点标注，5 版式 / 3 主题 / 配置驱动
- 🛡️ **合规与隐私**：药材/食品红线与禁用词前置；**不含任何历史用户敏感信息**

> 只产出文案、定价表与配图，不代上架、不处理交易收款。**不伪造商品图、不编造数据、不承诺收益或功效。**

## 隐私承诺
本仓库**不含任何真实个人信息、真实售价、真实货源联系方式或真实商品照片**；模板与示例均为占位符或虚构演示。运行时只采集完成当前任务必需的信息（发货省市、商品价格等），不索取密钥或私密身份信息。

## 目录结构
```
xianyu-listing-kit/
├── SKILL.md                        # Skill 主入口（触发条件、多轮工作流、边界）
├── scripts/
│   ├── pricing_calculator.py       # 行情价→零售价 + 运费/包邮方案
│   ├── platform_pricing.py         # 多平台定价对比（佣金/包邮/净收）
│   └── make_listing_images.py      # 配置驱动配图生成器
├── assets/config.template.json     # 配图配置模板（脱敏）
├── examples/demo.config.json       # 虚构示例配置
└── references/
    ├── dialogue-workflow.md        # 多轮问答澄清与迭代收敛（核心）
    ├── location-pricing.md         # 按发货地核价（核心）
    ├── platform-pricing.md         # 多平台定价敲定（核心）
    ├── pricing-playbook.md         # 行情查询渠道与换算方法
    ├── compliance.md               # 合规红线与禁用词
    ├── copywriting-guide.md        # 标题公式、卖点、FAQ、少客服
    ├── image-guide.md              # 配图版式与字段说明
    └── workflow.md                 # 完整 SOP 与自检清单
```

## 快速开始

### 1. 安装依赖
```bash
pip install pillow
```

### 2. 行情定价（基础价）
```bash
python scripts/pricing_calculator.py \
  --wholesale 2.5 --weight-kg 2.5 --multiplier 5 \
  --self-picked --rounding 1 --report 定价测算.md
```
常用参数：`--wholesale` 大货净货价(元/kg)、`--weight-kg` 份量、`--multiplier` 零售溢价倍数(3–8)、`--self-picked` 自采、`--loss-ratio` 损耗率、`--province-shipping/--near-shipping/--far-shipping/--remote-shipping` 各档运费、`--rounding` 取整步长。

### 3. 多平台敲价
```bash
python scripts/platform_pricing.py --base 30 --cost 8 --ship 8 --report 多平台定价.md
```
输出闲鱼 / 淘宝 / 拼多多 / 抖音小店 / 小红书的建议标价、运费承担、买家到手、平台扣费与卖家净收。

### 4. 生成配图
```bash
cp assets/config.template.json listing.config.json
# 编辑 listing.config.json：填 image_root、图片路径、文案、价格
python scripts/make_listing_images.py --config listing.config.json --out 上架配图
```

### 5. 多轮迭代
按 `references/dialogue-workflow.md`：把价格表与配图给用户看，按反馈只改 `listing.config.json` 对应字段重跑，逐轮收敛到可上架。

## 定价核心认知
> 大货批发价 ≠ 零售价；售价锚定「市场行情价值 × 份量 ÷ (1−损耗) × 零售溢价倍数」，自采自晒只增利润空间、不压低售价。包邮平台要把运费算进标价。行情与费率会波动，发布前复核；所有价格均为建议区间，不构成收益承诺。

## 作为 Skill 使用
将本目录放入 `~/.workbuddy/skills/`（或项目 `.workbuddy/skills/`），在对话中提及「给农产品/土特产写文案和配图」「按行情定价」「定省内省外价格」「多平台定价」即可自动触发。

## 配套展示
完整案例（两个脱敏实例 + 精选配图）见独立仓库 `xianyu-listing-showcase`。

## License
MIT © 见 [LICENSE](LICENSE)
