# Agentic Programming with SDD：15 分钟 Web App Demo 备选方案

首选「MyDay 今日节气卡」：输入生日和心情，本地算出星座和节气，再用两者生成一张 AI 海报。如果课堂必须演示实时 API，首选「今天像哪幅画」。

## 现有 MyDay 的改造边界

- 保留现有本地星座函数和 AI 生图体验。删掉地址、定位、地图和餐厅查询。天气依赖地图提供的坐标，首版一并去掉。
- 现有对话和生图共用 Quanzil 密钥，未核实到官方承诺的免费档。首版去掉独立对话，用课前准备好的本地模型替代生图接口，不产生按次 API 费用。
- 首版只做文生图，照片参与生图留作扩展。测试样图只验证页面，不算 AI 生图。

## 20 个免费第三方能力

调研日期：2026 年 12 月 11 日。以下按课堂适配度排序。在线免密钥不代表不限流，仍需用教室网络验证。本地库或数据随课程模板提供，运行时没有第三方调用配额。

| # | Demo | 第三方能力 | 免费方式与课堂限制 |
|---:|---|---|---|
| 1 | 今日节气卡：用当前节气为星座海报定主题 | [lunar-javascript](https://github.com/6tail/lunar-javascript) | 本地 MIT 库。无需位置，指定课堂时区并测试节气切换。 |
| 2 | 今日一诗：按心情挑一句唐诗，用诗意生成画面 | [chinese-poetry](https://github.com/chinese-poetry/chinese-poetry) | 本地数据。预选十几首古诗并标注心情，保留出处和仓库许可。 |
| 3 | 下个假期：显示假期倒计时，生成愿望卡 | [holiday-cn](https://github.com/NateScarlet/holiday-cn) | 本地 MIT 数据。按年更新，缺少年份时明确提示。 |
| 4 | 星座分身：生成可复现的头像，与 AI 海报并排展示 | [DiceBear](https://www.dicebear.com/how-to-use/js-library/) | 本地库。选明确标为 CC0 的风格。程序生成的头像不算 AI 生图。 |
| 5 | 今天像哪幅画：按心情搜一幅画，再生成个人版 | [克利夫兰艺术博物馆 API](https://openaccess-api.clevelandart.org/) | 在线免密钥。一次查询取作品和图片链接，只用标为 CC0 且有图的藏品。 |
| 6 | 宇宙明信片：用月球或星云实拍当灵感，生成个人版 | [NASA 图像与视频库](https://images.nasa.gov/docs/images.nasa.gov_api_docs.pdf) | 在线免密钥。使用搜索缩略图，逐图检查第三方权利。 |
| 7 | 今日配色：选主色，让 AI 按接口返回的配色出图 | [The Color API](https://www.thecolorapi.com/docs) | 在线免密钥。提交时调用一次，不跟随拖动请求，不把返回结果当开放数据集分发。 |
| 8 | 答题解锁海报：答一道题，解锁星座海报 | [Open Trivia DB](https://opentdb.com/api_config.php) | 在线免密钥。同一 IP 每 5 秒一次。课前预取英文题，按 CC BY-SA 4.0 署名。 |
| 9 | 心情贴纸卡：选两枚贴纸，叠在 AI 生成的背景上 | [OpenMoji](https://openmoji.org/) | 本地 SVG。图形采用 CC BY-SA 4.0，保留署名，改编图形按同一许可分发。 |
| 10 | 名画猜猜看：猜作者，揭晓后生成自己的版本 | [芝加哥艺术博物馆 API](https://api.artic.edu/docs/) | 在线免密钥。每 IP 每分钟 60 次匿名请求，只选有图的公版作品。 |
| 11 | 星座幸运物：按星座抽取一件博物馆藏品 | [大都会艺术博物馆 API](https://metmuseum.github.io/) | 在线免密钥。用固定藏品编号减少请求，核实公版标记和图片。 |
| 12 | 历史照片穿越卡：选一个年代，用档案照片做灵感生成海报 | [美国国会图书馆 API](https://www.loc.gov/apis/json-and-yaml/) | 在线免密钥。JSON 接口每分钟 20 次，课前核对所选照片权利。 |
| 13 | 今晚读什么：按主题抽一本书，生成自己的书封 | [Open Library](https://openlibrary.org/developers/api) | 在线免密钥。匿名一般每秒一次，只用书目字段，不依赖第三方封面。 |
| 14 | 经典小说角色卡：抽一本经典作品，生成一个虚构角色 | [Gutendex](https://gutendex.com/) | 在线免密钥。为托管实例准备书目样本，正文另查当地权利状态。 |
| 15 | 今日自然伙伴：查一种生物的真实名称，生成科普风格卡 | [GBIF 物种 API](https://techdocs.gbif.org/en/openapi/) | 在线读取免密钥。用预设学名避免同名，如用图片则另查许可。 |
| 16 | 零食标签猜猜看：猜样例商品的糖含量，揭晓后生成贴纸 | [Open Food Facts API](https://openfoodfacts.github.io/openfoodfacts-server/api/) | 在线只读免密钥。按条码单查，遵守限流和应用标识要求，测试无数据情况。 |
| 17 | 日落倒计时：按选定城市的日落时间生成壁纸 | [Sunrise-Sunset API](https://sunrise-sunset.org/api) | 在线免密钥。内置少量城市坐标，不接地图或定位，页面保留来源链接。 |
| 18 | 出生年份数据卡：用出生当年的公开指标生成数字海报 | [世界银行指标 API](https://datahelpdesk.worldbank.org/knowledgebase/articles/889392-about-the-indicators-api-documentation) | 在线免密钥。只查一个指标，注明来源，缺值时显示无数据。 |
| 19 | 三选一策展卡：选一件作品，为小展览生成海报 | [美国国家美术馆开放数据](https://github.com/NationalGalleryOfArt/opendata) | 本地摘录少量 CC0 藏品元数据。图片不随数据集授权，需另行确认。 |
| 20 | 星座灵感图鉴：展示一条可查证的星座相关事实，再生成插画 | [Wikidata](https://www.wikidata.org/wiki/Wikidata:Data_access) | 结构化数据采用 CC0。课前用固定实体编号保存所需字段，不在课堂运行复杂查询。 |

## 首选方案的 15 分钟安排

1. 课前：准备 Next.js 骨架、现有星座函数、节气库和生图接口。用 [ComfyUI 本地接口](https://docs.comfy.org/development/comfyui-server/comms_routes)和 [FLUX.1-schnell](https://huggingface.co/black-forest-labs/FLUX.1-schnell)在讲师机预热并实测出图耗时。安装和模型下载不计入课堂时间；这条路线使用现有硬件，不付 API 费。
2. 0 至 3 分钟，写规格：用户填生日、选心情并提交。页面显示星座和当前节气，并用两者和心情生成新图。生图失败时保留文字卡并提示重试。
3. 3 至 11 分钟，实现：让 Agent 实现一个页面和一个生图接口。文字先显示，图片完成后补上。不加账户、数据库或第二个数据源。
4. 11 至 15 分钟，验收：用固定日期和生日检查节气和星座，用固定失败响应检查重试提示，再用讲师机跑一次真实生图。

## 实时 API 备选的验收

- 选第 5 项「今天像哪幅画」时，用课堂网络实测一次接口请求。
- 测试有作品、无作品和网络失败三种情况。随模板附一条已核实为 CC0 的作品记录和图片；加载备用记录时显示「使用示例藏品」。
- 课堂只教一次普通 HTTP 调用和对应验收。首版不引入 MCP（模型上下文协议）。
