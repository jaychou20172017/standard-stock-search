# 检索一致性与证据规则

所有客户端使用相同规则。新报告必须通过共享 `report_data.mjs` 的证据校验；旧任务 JSON 缺少字段时补充真实证据，不自动升级、不填测试值绕过。两种 Excel 后端均执行同一校验。校验只能发现结构与一致性问题，不能证明网页或库存为真。

## 1. 固定本轮必查清单

开始检索前，按品类选定具体站点，将清单保存到 `coverage[id][stage].checks`；同条件复跑复用清单，新增渠道可追加，移除须记录原因。不要把某个品牌的站点强制用于所有品类。

大陆至少检查四类：`manufacturer` 原厂规格与渠道名单、`authorized` 名单中适用的授权渠道、`industrial` 国内垂直工控/工业品商城、`platform` 平台具体商家。全球阶段至少检查 `manufacturer` 原厂区域店、`distributor` 国际分销、`platform` 国际平台商家。每类至少一个适用品类的具体目标；不适用时说明原因，不伪造结果。受阻记 blocked，不能当作无货，也不能无限重试。

国内工控商城（industrial）按用户指定口径使用以下固定清单，保留米思米并新增九家：

1. 米思米
2. 震坤行
3. 西域
4. 怡合达
5. 京东工品汇
6. RS欧时（RS）
7. 云汉芯城
8. 贸泽电子（Mouser）
9. 得捷电子（DigiKey / Digi-Key）
10. 嘉立创FA

每项需求逐一记录这十个目标的检查结果；品类不适用或访问受阻仍保留对应记录并说明原因，不静默跳过。不适用判断须有品类范围依据，不能仅因搜索无结果认定不适用。这里的“国内”指面向大陆采购的渠道分类，不保证国内仓、品牌授权或可配送目的地。

百赞自动化、首宸合创工控商城已由用户明确剔除，不再列为检索目标或候选供货渠道；历史报告保留原始记录。RS、贸泽、得捷统一归入本清单，授权身份在证据字段单独核查，同一卖家不因不同分类或中英文名称重复计数。原厂官网、授权名录及平台具体商家的检查继续保留；米思米、京东工品汇等存在不同卖方时须记录实际卖家。

固定查询组合：品牌+完整型号+现货/库存；完整型号+价格；完整型号+收货地区；目标站点内的完整型号。保留空格和去空格变体；附加后缀只能作为扩展搜索词，不能自动视为等同。全球使用原厂料号+stock/in stock。记录实际查询，不复制计划冒充已执行。

访问受阻时继续检查其他渠道。在该产品的 `checks` 中保留 `status: "blocked"`，用 `result` 记录实际原因，可用 `follow_up` 写明已知证据之外还需核对的具体字段，并用 `checked_at` 保存查询时间。报价明细集中列出这些待补证记录，不计入合格报价。交付时优先提示补证后可能影响采购决定的记录。用户可提供自行查看的截图、渠道导出或正式报价单。核对来源、完整型号、数量、配送及时间后，只更新对应需求的证据和排名，再导出完整报告。保留首次受阻记录。补证所缺字段均已核对后，可在原检查的 `resolution` 写入来源、查询时间及处理结果，明细会将该记录标为已补证。仍缺证据时继续用 `follow_up` 记录缺项。

每个检查对象：`{kind,target,query,status,result}`。status 为 checked / blocked / not_applicable；result 写实际商品页/渠道名单链接与结果，或具体阻碍/不适用原因。类别已尝试不等于市场已穷尽。必查清单完成且补充查询没有新增可核验线索时停止；未完成保留未完成状态。

## 2. 库存必须绑定具体 SKU

### 清单归属与报价地域分开

coverage里的mainland/industrial只表示“在哪个阶段检查哪些渠道”，不能决定quotes.region。同一渠道的各区域站分别按本条报价来源判断。每条报价必填 `source_site`（实际站点名称）、`source_market`（站点服务市场的两位大写代码，如CN/US/HK/JP；无法确认填UNKNOWN）、`source_market_evidence`（国家/地区选择、市场声明或销售条款等证据及定位/链接）。网页语言、币种、域名后缀、企业总部或必查名单都不能单独证明来源市场。

source_market=CN时region=CN，其余为GLOBAL。UNKNOWN也放GLOBAL作为待核查的非大陆已确认记录，必须明示“来源市场未知”，不宣称已证实海外供货，不进入合格渠道。region不是仓库、制造原产地或收货地。origin仅填有依据的发货地；制造原产地另记notes，未确认仓库填未知。

中国站美元报价可为CN；美国站人民币报价仍为GLOBAL。中国站受阻、改查美国站时，国内清单保留受阻记录，美国站报价另列GLOBAL，不覆盖中国站状态，不拼接跨站价格与库存。

本次案例：贸泽仍在十家国内必查名单；已识别为美国站的报价应记录source_site=贸泽美国站、source_market=US、region=GLOBAL。原CN标记不得沿用。若只能取得摘要、无法确认站点市场，则填UNKNOWN；不能仅凭mouser.com或USD推定US。旧任务须补真实地域依据后才能重生成。

English: Checklist membership never determines quote region. Every quote requires source_site, source_market (two uppercase market-code letters, or UNKNOWN), and source_market_evidence from the actual market setting or sales terms. Language, currency, domain suffix and headquarters alone are insufficient. Only source_market=CN maps to region=CN; others map to GLOBAL. UNKNOWN is explicitly unresolved and never qualifies. Warehouse origin, manufacturing origin, destination and source market are separate facts. Keep a blocked China-site check when adding a US-site quote; never splice their price and stock. USD on a verified China site remains CN; CNY on a US site remains GLOBAL.

记录展示型号、厂商订货号、页面选中的 SKU、库存字段及单位。用 `stock_sku` 记录库存对应型号/订货号，`stock_scope` 只能在关联确认时填 sku；`stock_evidence` 保存同一目标行/选项中型号与数量的证据摘录及定位。stock_sku 与展示型号不同须有 `stock_mapping`，例如原厂订货号映射。

默认 SKU、全系列总库存、聚合平台库存、工厂库存不能直接归为目标 SKU 的可售现货。未关联的 `stock_packs=null`，将页面观察值写 notes，说明对象不明。未来发货日期不是零库存证据；只有明确数量为零才填0。缓存或历史摘要可保留目标SKU观察数量，但 source_level=lead，不当作当前供货确认。

完整型号相异（包括缺2M、增加OMS/BY OMS等）时，exact=true 需要 `model_mapping` 记录原厂或可靠技术资料的对应关系及链接。不能只按字符串相似判断，也不能因空格不同排除同型号。

## 3. 证据分层与输出检查

每条报价提供 `source_level`、`source_excerpt`（简短原文及定位）。
- lead：搜索摘要、聚合条目、过期缓存、无法核实的页面。三个核实布尔值均不能为true。
- page：具体商品页证据已定位，但采购条件尚未全部确认。未知条件保持false，并说明“待确认”不是判假。
- confirmed：完整型号、数量、全新原装依据、可配送目的地、用户实际要求的交期及其他条件都有证据。仍须通过数量、MOQ、倍数等计算才可列为合格。未指定到货日期不额外要求一个用户未提出的日期；需要确认可向目的地供货。

`authenticity_evidence` 记录原厂/授权身份、适用范围及全新状态，不以卖家自称原装或与原厂有无股权关系判断真假。`delivery_evidence` 记录目的地配送及已提出的交期条件。仅网页确认不等于锁库存或供货保证；报告必须保留数据时间、查询时间及缓存状态。

同一链接引用不同商家必须有不同且可复查的 `source_locator`（商家ID/商品ID/页面位置）和证据摘录，否则拒绝输出。相同商家的不同站点可用一致的 `seller_id`，不得把多站缓存相加为多份库存。

有数值报价必须保存 `price_tiers:[{min,max,price}]`（按包装计，明确无上限才为null）及 `price_evidence`。按需求数量/pack_units取适用档；最高适用下限优先。price_pack及tier_min_packs/tier_max_packs必须与其一致。标准包装数不自动等于采购倍数；阶梯价单位和库存单位分别核实。未确认20个适用价时 price_pack=null，观察到的单件价或价格区间写notes。

报告继续使用三张表、34列明细：判定依据前标注证据层级，查询说明追加必查清单。候选数与已确认渠道数分开说明，不以更多条目宣称更高准确率。

## English execution contract

Apply these rules in every client and language. Before searching, save category-appropriate named targets in coverage checks and reuse them on reruns. Mainland requires manufacturer, authorized, industrial, platform; global requires manufacturer, distributor, platform. Each check has kind, target, actual query, status (checked/blocked/not_applicable), and result with a source or reason. Record blocked access, never infer no stock.

For mainland industrial checks, the user-selected fixed list is MISUMI, ZKH, EHS (西域), Yiheda, JD Industrial, RS, ICKey (云汉芯城), Mouser, DigiKey, and 嘉立创FA. Record all ten targets per request, including explicit blocked or evidence-based not_applicable outcomes. Exclude 百赞自动化 and 首宸合创工控商城 from future searches and candidate suppliers; preserve historical reports. RS, Mouser and DigiKey belong to this category for this workflow; verify authorization separately and avoid counting the same seller twice across categories or aliases. Mainland classification does not prove mainland warehouse location or delivery eligibility. Record the actual seller on marketplaces.

Every quote needs source_level (lead/page/confirmed) and source_excerpt. Leads cannot assert exact/original_verified/conditions_met. Only confirmed evidence can qualify, subject to core quantity/MOQ/multiple validation. Bind numeric stock to stock_scope=sku, stock_sku and stock_evidence; supply stock_mapping when identifiers differ. Unknown/default/series stock stays null. Missing or extra model suffixes require model_mapping before exact=true. Preserve cache dates; historic observations remain leads.

Verified originality needs authenticity_evidence; verified destination conditions need delivery_evidence. Do not invent an arrival deadline if none was requested. Different sellers sharing a URL require distinct source_locator evidence. Use seller_id for canonical seller identity. Numeric price_pack requires source price_tiers (min/max/price, in packs), price_evidence and the correct tier for requested quantity. Unknown prices stay null with observations in notes. Structural validation cannot verify truth. Old JSON must be re-evidenced, never silently grandfathered into a new report.
