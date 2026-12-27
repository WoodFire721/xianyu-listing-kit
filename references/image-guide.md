# 配图生成器使用指南

`scripts/make_listing_images.py` 是**配置驱动**的闲鱼上架图生成器：只对你自己的真实实拍做调色、裁切、排版和文字标注，输出竖版 1080×1440（适合手机浏览）PNG。

## 一、依赖与运行
```bash
pip install pillow
python scripts/make_listing_images.py --config 你的配置.json --out 上架配图
```
字体自动探测 Windows / macOS / Linux 的中文字体（微软雅黑、苹方、思源黑体、文泉驿等），找不到则回退默认字体。非 Windows 用户若中文显示为方块，安装任一中文字体或在脚本 `candidates_*` 列表加入本机字体路径。

## 二、配色主题
| theme | 风格 | 适用 |
|---|---|---|
| `forest` | 深绿 + 暖金 + 米白 | 园艺基质、菌渣、草木灰、绿植 |
| `berry` | 紫黑 + 古铜 + 米白 | 浆果类、干货、中药材 |
| `earth` | 棕褐 + 琥珀 + 米白 | 土特产、干货、根类 |

也可在配置中加 `colors` 覆盖任意字段：`primary / mid / accent / cream / soft1 / soft2 / price / warn / ink`（十六进制色值）。

## 三、5 种版式与字段
配置顶层：`theme`、`enhance`（0–1.5 美化强度，建议 1.0）、`image_root`（图片相对路径基准目录）、`slides`（数组，按顺序生成 `闲鱼图N_名字.png`）。

| type | 版式 | 主要字段 |
|---|---|---|
| `cover` | 全图铺底 + 上下渐变 + 标题 + 卖点胶囊 + 价格行 | `image, badge, title, subtitle, line, tags[], footer, price_line` |
| `compare` | 双图并排 + 两栏对比卡 + 底部提示 | `title, subtitle, left_image, right_image, left_label, right_label, left_card_title, left_card_body, right_card_title, right_card_body, note` |
| `feature` | 主图 + 编号卖点列表（4 条最佳） | `title, subtitle, image, items[[标题, 说明]...]` |
| `usage` | 3 个信息卡 + 底部提示条 | `title, subtitle, steps[[序号, 标题, 正文]...], tip_title, tip_body` |
| `spec` | 规格卡 + 价格卡 + 运费卡（高度自适应） | `title, subtitle, spec_label, spec_lines[], price_label, price_lines[], ship_label, ship_lines, footer` |

- `tags` 建议 ≤4 个，过多会超出画布宽度
- `spec_lines` / `price_lines` / `ship_lines` 行数变化会自动调整卡片高度
- `image_root` 与图片路径若为相对路径，一律**基于配置文件所在目录**解析，保证在任意工作目录下都能运行；也可用绝对路径

## 四、文字排版约定
- 脚本内置按字宽自动换行，正文用 `\n` 手动控制换行更稳
- 避免使用 emoji（如 ⚠ ✅），部分中文字体不支持会显示成方框；用「注意」「重要」等纯文字标签替代
- 标题字号 `title_size` 可在 `cover` 中调小以防溢出

## 五、诚实原则（铁律）
- **只用真实实拍**；调色强度保持克制，不改变商品真实颜色与品相
- 不生成、不合成「开花效果」「 Virtually 丰产」等对比图或伪造成品图
- 若只有鲜果图、没有干货成品图，就如实用鲜果图并注明，建议用户补拍成品实拍
