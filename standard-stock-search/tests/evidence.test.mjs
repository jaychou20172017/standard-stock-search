import test from 'node:test';
import assert from 'node:assert/strict';
import {buildSheets} from '../scripts/report_data.mjs';
const check=kind=>({kind,target:'离线测试站',query:'模拟查询',status:'checked',result:'https://example.com/item 仅测试'});
function task(){const t=baseTask();Object.assign(t.quotes[0],{source_site:'模拟中国站',source_market:'CN',source_market_evidence:'模拟市场选择：中国大陆'});return t;}
function baseTask(){return {requests:[{id:'1',name:'模拟',brand:'模拟',model:'A 2M',quantity:20,unit:'个',country:'中国',city:'深圳'}],quotes:[{request_id:'1',channel:'测试商家',region:'CN',model:'A 2M',url:'https://example.com/item',checked_at:'2026-11-29T10:00:00+08:00',evidence:'模拟证据',source_level:'confirmed',source_excerpt:'模拟商品行',exact:true,original_verified:true,conditions_met:true,authenticity_evidence:'模拟原厂全新',delivery_evidence:'模拟深圳配送',pack_units:1,stock_packs:20,stock_scope:'sku',stock_sku:'A 2M',stock_evidence:'模拟A 2M库存20',moq_packs:1,multiple_packs:1,price_pack:8,currency:'CNY',tier_min_packs:10,tier_max_packs:null,price_tiers:[{min:1,max:9,price:10},{min:10,max:null,price:8}],price_evidence:'模拟阶梯'}],coverage:{'1':{mainland:{complete:true,queries:['模拟'],scope:'模拟',stop_reason:'结束',checks:['manufacturer','authorized','industrial','platform'].map(check)},global:{complete:true,queries:['模拟'],scope:'模拟',stop_reason:'结束',checks:['manufacturer','distributor','platform'].map(check)}}}};}
test('完整证据可生成三页并按20件档取价',()=>{const s=buildSheets('report',task());assert.equal(s.length,3);assert.equal(s[0].rows[0][9],1);assert.equal(s[1].rows[0][13],8);assert.match(s[1].rows[0][23],/采购条件已确认/);});
test('系列库存、缺后缀、错误价档、复用商家链接均拦截',()=>{
 for(const patch of [{stock_scope:'series'},{stock_sku:'B'},{model:'A'},{price_pack:10,tier_min_packs:1,tier_max_packs:9},{source_level:'lead'}]){const t=task();Object.assign(t.quotes[0],patch);assert.throws(()=>buildSheets('report',t),/证据校验/);}
 const t=task();t.quotes.push({...t.quotes[0],channel:'另一个商家'});assert.throws(()=>buildSheets('report',t),/不同商家/);
});
test('缺少必查类别拒绝；blocked保留范围限制',()=>{const t=task();t.coverage['1'].mainland.checks.pop();assert.throws(()=>buildSheets('report',t),/platform/);t.coverage['1'].mainland.checks.push({...check('platform'),status:'blocked',result:'访问受阻，无库存结论'});assert.equal(buildSheets('report',t).length,3);});
test('受阻渠道在零报价及有报价时均显示待补证，且不计入排名',()=>{
 const t=task();
 t.coverage['1'].mainland.checks.push({...check('industrial'),target:'京东工品汇',status:'blocked',result:'需要企业账号查看库存'});
 for(const count of [1,0]){
  if(!count)t.quotes=[];
  const [summary,detail,notes]=buildSheets('report',t);
  const fields=Object.fromEntries(detail.labels.map((key,index)=>[key,detail.rows.at(-1)[index]]));
  assert.equal(summary.rows[0][9],count);
  assert.equal(detail.rows.length,count+1);
  assert.equal(fields['渠道名称'],'京东工品汇');
  assert.equal(fields['记录类型'],'访问受阻 · 待补证');
  assert.equal(fields['访问受阻原因'],'需要企业账号查看库存');
  assert.match(fields['待补证字段/处理结果'],/A 2M.*20个.*深圳/);
  assert.equal(fields['库存/包装'],'未知');
  assert.equal(fields['人民币参考单位价'],'未知');
  assert.equal(fields['条件满足'],'否');
  assert.equal(fields['组内排名'],'未知');
  assert.equal(fields['查询时间'],'未知');
  assert.ok(notes.rows.some(row=>row[1].includes('需要企业账号查看库存')));
 }
});
test('未知库存不改成零、网页证据不进入合格数',()=>{const t=task();Object.assign(t.quotes[0],{stock_packs:null,source_level:'page'});const s=buildSheets('report',t);assert.equal(s[0].rows[0][9],0);assert.equal(s[1].rows[0][14],'未知');assert.match(s[1].rows[0][23],/网页证据/);});
test('型号原厂映射可支持后缀，不凭字面误排',()=>{const t=task();Object.assign(t.quotes[0],{model:'A 2M OMS',model_mapping:'模拟原厂资料对应A 2M',stock_sku:'A 2M OMS'});assert.equal(buildSheets('report',t)[0].rows[0][9],1);});
test('国内必查名单中的美国站报价必须GLOBAL且不能省略全球覆盖',()=>{const t=task();Object.assign(t.quotes[0],{channel:'Mouser',source_site:'模拟美国站',source_market:'US',source_market_evidence:'模拟地区选择United States',currency:'USD'});assert.throws(()=>buildSheets('report',t),/报价地域/);t.quotes[0].region='GLOBAL';assert.equal(buildSheets('report',t)[1].rows[0][4],'GLOBAL');delete t.coverage['1'].global;assert.throws(()=>buildSheets('report',t),/全球/);});
test('币种不决定来源市场：中国站USD、美国站CNY均可',()=>{for(const [market,region,currency] of [['CN','CN','USD'],['US','GLOBAL','CNY']]){const t=task();Object.assign(t.quotes[0],{source_market:market,region,currency});assert.equal(buildSheets('report',t)[1].rows[0][4],region);}});
test('缺少地域依据拒绝；来源市场未知不算合格',()=>{const t=task();delete t.quotes[0].source_market_evidence;assert.throws(()=>buildSheets('report',t),/地域依据/);Object.assign(t.quotes[0],{source_market:'UNKNOWN',region:'GLOBAL',source_market_evidence:'只取得摘要，市场设置无法核实'});const s=buildSheets('report',t);assert.equal(s[0].rows[0][9],0);assert.match(s[1].rows[0][29],/来源市场未确认/);});
