// Structural evidence checks; these cannot authenticate websites or seller claims.
const present=x=>typeof x==='string'&&x.trim().length>0;
const normalized=x=>String(x??'').toUpperCase().replace(/\s+/g,'');
const finite=x=>typeof x==='number'&&Number.isFinite(x);
export function auditEvidence(task){
 const errors=[];
 const fail=(id,msg)=>errors.push(`${id}: ${msg}`);
 for(const r of task.requests||[]){
  if(['待补充','待用户确认'].includes(r.status))continue;
  for(const [stage,c] of Object.entries(task.coverage?.[r.id]||{})){
   const required=stage==='mainland'?['manufacturer','authorized','industrial','platform']:['manufacturer','distributor','platform'];
   const checks=c.checks||[];
   for(const kind of required)if(!checks.some(x=>x.kind===kind))fail(r.id,`${stage} 缺少必查类别 ${kind}`);
   for(const x of checks)if(!present(x.target)||!present(x.query)||!present(x.result)||!['checked','blocked','not_applicable'].includes(x.status))fail(r.id,`${stage} 必查记录缺少目标/实际查询/结果或阻碍`);
  }
 }
 const urls=new Map();
 for(const q of task.quotes||[]){
  const id=`${q.request_id}/${q.channel}`;
  const r=task.requests?.find(x=>x.id===q.request_id);
  if(!r){fail(id,'报价关联未知需求');continue;}
  if(!present(q.source_site)||!present(q.source_market_evidence)||!(/^[A-Z]{2}$/.test(q.source_market||'')||q.source_market==='UNKNOWN'))fail(id,'缺少报价来源站点、市场代码或地域依据');
  else if(q.region!==(q.source_market==='CN'?'CN':'GLOBAL'))fail(id,'报价地域与来源市场不一致；不得按必查清单归属或币种分类');
  if(!['lead','page','confirmed'].includes(q.source_level))fail(id,'缺少 source_level：lead/page/confirmed');
  if(!present(q.source_excerpt))fail(id,'缺少可定位的原始证据摘录');
  if(q.exact===true&&normalized(q.model)!==normalized(r.model)&&!present(q.model_mapping))fail(id,'展示型号不同或缺后缀，完全匹配需要型号映射证据');
  if(q.source_level==='lead'&&(q.exact===true||q.original_verified===true||q.conditions_met===true))fail(id,'线索级证据不得标为已核实条件');
  if(finite(q.stock_packs)){
   if(q.stock_packs<0||q.stock_scope!=='sku'||!present(q.stock_sku)||!present(q.stock_evidence))fail(id,'库存数量必须绑定具体SKU和库存证据；默认/系列/无法关联的数量填null');
   if(normalized(q.stock_sku)!==normalized(q.model)&&!present(q.stock_mapping))fail(id,'库存SKU与展示型号不同，缺少映射证据');
  }
  if(q.conditions_met===true&&!present(q.delivery_evidence))fail(id,'缺少收货地配送及用户要求的交期证据');
  if(q.original_verified===true&&!present(q.authenticity_evidence))fail(id,'缺少原厂/授权身份及全新状态证据');
  if(q.source_level==='confirmed'&&(!q.exact||!q.original_verified||!q.conditions_met))fail(id,'confirmed必须有全部条件证据');
  if(finite(q.price_pack)){
   const tiers=q.price_tiers||[];
   const units=r.quantity/q.pack_units;
   const usable=tiers.filter(t=>finite(t.min)&&t.min>=0&&(t.max===null||finite(t.max)&&t.max>=t.min)&&finite(t.price)&&t.price>0);
   const candidates=usable.filter(t=>t.min<=units&&(t.max===null||units<=t.max)).sort((a,b)=>b.min-a.min);
   const tier=candidates[0];
   if(!finite(q.pack_units)||q.pack_units<=0||!tier||tier.price!==q.price_pack||tier.min!==q.tier_min_packs||(tier.max??null)!==(q.tier_max_packs??null)||!present(q.price_evidence))fail(id,'报价未匹配需求数量适用阶梯；未确认价格填null并保留观察值');
  }
  if(present(q.url)){
   const u=new URL(q.url);u.hash='';u.searchParams.sort();
   const key=u.href, seller=q.seller_id||q.channel;
   const previous=urls.get(key)||[];
   for(const p of previous)if(p.seller!==seller&&!(present(p.locator)&&present(q.source_locator)&&p.locator!==q.source_locator))fail(id,'同一来源链接用于不同商家，缺少可区分的商家定位证据');
   previous.push({seller,locator:q.source_locator});urls.set(key,previous);
  }
 }
 if(errors.length)throw Error('证据校验未通过：\n'+[...new Set(errors)].join('\n'));
}
export function evidenceStage(q){return q.eligible&&q.source_level==='confirmed'?'采购条件已确认':q.source_level==='lead'?'候选线索':'网页证据／采购条件待确认';}
