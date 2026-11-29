// Offline fixture. No supplier or market data.
import fs from 'node:fs/promises';
const dir=process.argv[2];await fs.mkdir(dir,{recursive:true});
const requests=[{id:'001',name:'测试商品（模拟）',brand:'测试品牌',model:'001-A',quantity:20,unit:'个',country:'中国大陆',city:'上海'},{id:'002',name:'零结果商品（模拟）',brand:'测试品牌',model:'002',quantity:1,unit:'套',country:'中国大陆',city:'北京'}];
const c={complete:true,queries:['仅离线模拟'],scope:'模拟数据',stop_reason:'测试结束',checked_at:'2026-10-18T10:00:00+08:00',obstacles:[]};
const quotes=[{request_id:'001',channel:'模拟渠道',channel_type:'模拟授权代理',region:'CN',brand:'测试品牌',model:'001-A',url:'https://example.com/item',checked_at:c.checked_at,evidence:'仅离线测试，不是真实报价',exact:true,original_verified:true,conditions_met:true,pack_units:10,stock_packs:3,moq_packs:1,multiple_packs:1,price_pack:100,currency:'CNY',tier_min_packs:1,tax:'含税',stock_status:'模拟',shipping:'未知',notes:'不得用于采购'}];
const checks=kinds=>kinds.map(kind=>({kind,target:'模拟站点',query:'离线模拟',status:'checked',result:'仅测试'}));
Object.assign(quotes[0],{source_site:'模拟中国站',source_market:'CN',source_market_evidence:'模拟市场设置为中国大陆'});
Object.assign(quotes[0],{source_level:'confirmed',source_excerpt:'模拟原文',stock_scope:'sku',stock_sku:'001-A',stock_evidence:'模拟库存3包装',authenticity_evidence:'模拟原厂全新',delivery_evidence:'模拟上海配送',price_tiers:[{min:1,max:null,price:100}],price_evidence:'模拟阶梯'});
c.checks=checks(['manufacturer','authorized','industrial','platform']);
const global={...c,checks:checks(['manufacturer','distributor','platform'])};
await fs.writeFile(dir+'/task.json',JSON.stringify({requests,quotes,coverage:{'001':{mainland:c},'002':{mainland:c,global}}}));
