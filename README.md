# 标准品现货搜索 Skill

中文 | [English](README.en.md)

输入品牌、完整型号、数量和收货地，搜索公开现货渠道，整理库存、报价、来源和待确认事项，输出三页 Excel。适合标准品采购和急料寻源的前期信息整理。

[观看 76 秒演示](docs/promotion/assets/demo.mp4) · [首次试用](docs/promotion/quick-start.md) · [下载示例报告](docs/promotion/example/现货搜索报告-试跑.xlsx) · [常见问题](docs/promotion/faq.md)

[![标准品现货搜索演示封面](docs/promotion/assets/cover.png)](docs/promotion/assets/demo.mp4)

## 新版规则试跑

需求：OMRON E2E-X2D1-N 2M、20个、收货中国深圳。2026年11月29日完成有限公开检索，十家指定渠道均留有查询结果或访问阻碍记录；保留8条商品线索，0家采购条件全部确认。库存和报价包含历史缓存，不代表当前可售量，也不表示市场无货。

新版规则固定渠道检查清单、要求库存绑定具体SKU，并区分候选线索、网页证据和采购条件已确认。报价按实际来源市场分类，不能按必查名单或币种分类；来源市场不明须明示待核实。

查看[完整案例与限制](docs/promotion/case-study.md)。上方76秒视频及封面展示此前WorkBuddy的E2E-X5ME1-Z案例，仅作历史操作演示，与当前下载的E2E-X2D1-N 2M报告不是同一次运行。

## 交付什么

| 工作表 | 用途 |
| --- | --- |
| 需求汇总 | 核对型号、数量、收货地与采购条件 |
| 渠道报价明细 | 查看型号匹配、报价单位、库存、来源及待确认原因 |
| 查询说明 | 查看检索范围、比较口径和访问限制 |

优先搜索中国大陆，按约定条件扩展全球。单产品可聊天填写，多产品使用 Excel 模板。仅查询公开信息，不自动登录、联系商家或下单。报价与库存需要按查询时间理解。

## 开始使用

1. 通过本页 Code → Download ZIP 下载并解压。
2. 找到仓库内完整的 `standard-stock-search/` 技能目录，保留 SKILL.md、references、scripts 与 assets。
3. 按[首次试用指南](docs/promotion/quick-start.md)加载技能、检查运行条件，再提交需求。技能需要有联网、读取文件和生成 Excel 能力的 Agent。

```text
请使用 standard-stock-search 搜索现货。
品牌：OMRON / 欧姆龙
完整型号：E2E-X2D1-N 2M
数量：20 个
收货地：中国大陆深圳
要求：全新原装、完整型号匹配、不接受替代、不拼单。
这是演示试跑。请先核对技术条件，保留来源和待确认项，输出三页 Excel。
```

完整[示例需求](docs/promotion/example/示例需求.txt)采用用户明确提供的型号、数量和收货地；其他条件注明为skill默认值。新运行应重新联网，结果无需与历史报告相同。

## 运行与验证状态

本次同时更新技能指令、共享报告校验及示例。19项逻辑测试和5项便携报告后端测试通过；这些离线检查不能证明供应商或库存真实性。旧任务JSON须补齐证据字段，不能直接按新规则重生成。

已有 Codex 本机测试记录；本次有用户提供的 WorkBuddy 单次结果录屏和 Excel，但未记录客户端版本、完整安装流程与新电脑验证。其他客户端仍按[验收记录](验收记录.md)和[平台说明](standard-stock-search/references/platforms.md)逐项验证。

中英文文档共用代码，Excel 标签、命令提示及枚举值仍为中文。更多说明见[使用说明](使用说明.md)与[英文首页](README.en.md)。

## 试用反馈

欢迎用一个公开型号试跑，并按[反馈问题](docs/promotion/feedback.md)记录安装、首次任务和再次使用情况。公开反馈请先脱敏。

<sub>许可</sub>

<sub>Copyright (c) 2026 Zhou Jie。</sub>

<sub>源码公开，采用自定义许可。非商业用途免费使用，其他使用须取得书面授权；不标称为标准开源许可。Agent 订阅或其他第三方费用另计。</sub>

<sub>完整条款见[LICENSE](LICENSE)，申请方式见[商业授权说明](standard-stock-search/COMMERCIAL-LICENSE.md)。商业授权联系：3504264104@qq.com。</sub>

## v0.1.13 运行前更新

必查渠道名称统一为“京东工品汇”。每次调用先运行 `python3 scripts/ensure_latest.py`，核对GitHub最新正式发行版，发现新版自动备份、校验并更新后使用。失败则暂停。更新后重新读取规则；旧版首次需要安装含更新器的完整包。详见[更新机制](standard-stock-search/references/updates.md)。
