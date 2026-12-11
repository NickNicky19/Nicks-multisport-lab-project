// Invented software records from the Python constructor only. No new source
// collection, forecast issuance, model evaluation or publication occurs here.
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash,webcrypto} from 'node:crypto';
import {RECOVERED_PERFORMANCE_MAX_BYTES,PRODUCTION_CLIENT_MAX_BYTES,PRODUCTION_MAX_TOTAL_BYTES,validateRecoveredPerformanceDescriptor,validateRecoveredPerformance,verifyRecoveredPerformance,validateProductionIndex,renderRecoveredPerformance} from '../production.mjs';
import {loadProductionDate} from '../snapshot.mjs';
const canonical=v=>v&&typeof v==='object'?Array.isArray(v)?`[${v.map(canonical).join(',')}]`:`{${Object.keys(v).sort().map(k=>`${JSON.stringify(k)}:${canonical(v[k])}`).join(',')}}`:JSON.stringify(v);
const hash=v=>createHash('sha256').update(typeof v==='string'?v:canonical(v)).digest('hex');
const seal=(body,key)=>{const {[key]:_,...unsigned}=body;return {...unsigned,[key]:hash(unsigned)};};
const fixture=JSON.parse(readFileSync(new URL('../../tests/fixtures/sdv-recovered-performance-synthetic.json',import.meta.url),'utf8'));
const original=JSON.parse(readFileSync(new URL('../../tests/fixtures/sdv-production-synthetic.json',import.meta.url),'utf8'));
const wire=(body=fixture.summary)=>{const summary=seal(structuredClone(body),'summary_id'),raw=new TextEncoder().encode(canonical(summary));return {summary,raw,descriptor:{path:`sdv-recovered-performance.${hash(canonical(summary))}.json`,sha256:hash(canonical(summary)),bytes:raw.byteLength,as_of:summary.as_of,status:'STATIC_RECOVERY_CHECKPOINT'}};};
const stamp=ms=>new Date(ms).toISOString().replace('.000Z','.000000Z');
function frame(checkpoint=wire()) {
 const b=structuredClone(original),generated=fixture.at;
 b.index.schema_version='nba-sdv-production-public-index-v2';b.index.generated_at=generated;b.index.recovered_performance=checkpoint.descriptor;b.index.recovered_performance_error=null;
 let check=Date.parse(generated)+60000;while(![2,17,32,47].includes(new Date(check).getUTCMinutes()))check+=60000;
 b.index.operations.next_configured_check_at=stamp(check);
 b.index.coverage.from_game_date=new Date(Date.parse(generated.slice(0,10)+'T00:00:00Z')-6*86400000).toISOString().slice(0,10);
 b.pages=b.pages.map(p=>seal({...p,generated_at:generated},'page_id'));
 b.index.pages=b.pages.map(p=>({path:`sdv-production-page.${hash(p)}.json`,sha256:hash(p),generated_at:generated,game_date:p.game_date,record_count:p.records.length}));
 b.index=seal(b.index,'index_id');
 const assets=new Map(b.pages.map((p,n)=>[`./data/${b.index.pages[n].path}`,new TextEncoder().encode(canonical(p))]));assets.set('./data/'+checkpoint.descriptor.path,checkpoint.raw);
 return {...b,checkpoint,assets};
}
const read=(b,fetcher)=>loadProductionDate(b.index,{view:'performance',now:Date.parse(fixture.at),fetcher,cryptoProvider:webcrypto});

test('Python-created dated recovery checkpoint independently verifies all hashes, native identities and adverse scores',async()=>{
 const raw=new TextEncoder().encode(canonical(fixture.summary));assert.equal(raw.byteLength,fixture.descriptor.bytes);
 const before=JSON.stringify(fixture);const body=await verifyRecoveredPerformance(raw,fixture.descriptor,fixture.at,webcrypto);
 assert.equal(body.groups.length,2);assert.equal(body.counts.forecasts,2);assert.equal(body.counts.players,1);assert.equal(body.counts.events,1);
 assert.equal(body.groups.every(g=>g.categories.length===14),true);assert.ok(body.groups.some(g=>g.categories.some(c=>c.log_loss_status==='ZERO_SUPPORT')));
 assert.equal(JSON.stringify(fixture),before);assert.equal(RECOVERED_PERFORMANCE_MAX_BYTES,131072);assert.equal(PRODUCTION_CLIENT_MAX_BYTES,64*1024*1024);assert.equal(PRODUCTION_MAX_TOTAL_BYTES,512*1024*1024);
});

test('checksum-consistent wrong meaning rejects rather than becoming recovered prospective performance',async()=>{
 const changes=[
  b=>b.evidence_lane='RECONSTRUCTED_RESEARCH',b=>b.market_line_evaluation='QUALIFIED',
  b=>b.groups[0].model_version='another-model',b=>b.groups[0].period='first_quarter',
  b=>b.groups[0].conditioning='UNCONDITIONAL',b=>delete b.groups[0].season_type,b=>b.groups[0].season_type='4',b=>b.groups[0].season_ending_year=2101,b=>b.groups[0].categories.pop(),
  b=>b.groups[0].categories[0].n++,b=>b.groups[0].categories[0].mae=3.5,
  b=>b.groups[0].categories[0].mae='3.50',b=>b.groups[0].categories[0].bias='999',
  b=>b.groups[0].categories[0].interval80_coverage='1.1',
  b=>{const m=b.groups[0].categories.find(c=>c.log_loss_status==='ZERO_SUPPORT');m.log_loss_status='FINITE';m.mean_log_loss='0';},
  b=>b.groups[0].categories.find(c=>c.code==='DD').mean_brier='0.9',
  b=>b.counts.pending_grades++,b=>b.counts.players=0,b=>b.groups[0].players=0,b=>b.groups[0].history_panel_cutoff=b.as_of,b=>b.groups.push(structuredClone(b.groups[0])),
  b=>b.source_shards[0].recovered_at=stamp(Date.parse(b.as_of)+1000),
  b=>b.generated_at=stamp(Date.parse(b.as_of)-1000),
  b=>b.source_shards[0].snapshot_sha256='not-a-hash',
  b=>b.groups[0].cycle_ids=['prod-20261024-999-aaaaaaaaaaaa'],
  b=>b.coverage.unrecovered_shards=[b.source_shards[0].branch],
  b=>{for(const g of b.groups){g.game_date='2026-10-25';g.cycle_ids=g.cycle_ids.map(c=>c.replace('20261024','20261025'));}for(const r of b.source_shards)r.branch=r.branch.replace('20261024','20261025');b.coverage.from_game_date=b.coverage.to_game_date='2026-10-25';},
 ];
 for(const change of changes){const b=structuredClone(fixture.summary);change(b);const bad=wire(b);await assert.rejects(verifyRecoveredPerformance(bad.raw,bad.descriptor,fixture.at,webcrypto));}
});

test('recovered checkpoints require a real bounded inventory rather than a checksummed empty success',async()=>{
 const empty=structuredClone(fixture.summary);empty.source_shards=[];empty.groups=[];
 empty.counts=Object.fromEntries(Object.keys(empty.counts).map(key=>[key,0]));
 empty.coverage={status:'COMPLETE_RETAINED_INVENTORY',requested_shards:0,recovered_shards:0,unrecovered_shards:[],from_game_date:null,to_game_date:null};
 const bad=wire(empty);await assert.rejects(verifyRecoveredPerformance(bad.raw,bad.descriptor,fixture.at,webcrypto),/shard inventory/);
 for(const change of [b=>b.counts.grades=1000001,b=>b.groups.reverse(),b=>b.groups[0].season_ending_year=2100,b=>b.groups[0].categories[0].mae='1.'+'0'.repeat(255)+'1']){
  const body=structuredClone(fixture.summary);change(body);const bad=wire(body);await assert.rejects(verifyRecoveredPerformance(bad.raw,bad.descriptor,fixture.at,webcrypto));
 }
});

test('summary hash identities reject singleton-array coercion at every newly supported location',async()=>{
 const paths=[['originals_digest'],['source_registry','commit'],['source_registry','registry_id'],
  ['source_shards',0,'commit'],['source_shards',0,'snapshot_sha256'],['source_shards',0,'projection_sha256'],
  ['source_shards',0,'snapshot_ref','sha256'],['source_shards',0,'snapshot_ref','tag'],['source_shards',0,'snapshot_ref','name'],
  ['groups',0,'producer_commit'],['groups',0,'producer_binding_id']];
 for(const path of paths){const body=structuredClone(fixture.summary);let parent=body;for(const key of path.slice(0,-1))parent=parent[key];const key=path.at(-1);parent[key]=[parent[key]];
  const bad=wire(body);await assert.rejects(verifyRecoveredPerformance(bad.raw,bad.descriptor,fixture.at,webcrypto),undefined,path.join('.'));
 }
 const invalidId=structuredClone(fixture.summary);invalidId.summary_id=[invalidId.summary_id];assert.throws(()=>validateRecoveredPerformance(invalidId,fixture.descriptor,fixture.at),/scientific scope/);
 assert.throws(()=>validateRecoveredPerformanceDescriptor({...fixture.descriptor,sha256:[fixture.descriptor.sha256]},fixture.at),/descriptor/);
});

test('production archive part tags retain exact month and content bindings',async()=>{
 const base='nml-nba-records-v1-202612';
 for(const tag of [base,base+'-p01',base+'-p99']){
  const body=structuredClone(fixture.summary);body.source_shards[0].snapshot_ref.tag=tag;const part=wire(body);
  const checked=await verifyRecoveredPerformance(part.raw,part.descriptor,fixture.at,webcrypto);
  assert.equal(checked.source_shards[0].snapshot_ref.tag,tag);
 }
 for(const tag of [base+'-p00',base+'-p1',base+'-p100',base+'-P01',base+'-p01/x',base+'-p01-p02',
  'nml-nba-records-v1-202613-p01','nml-nba-records-v1-000012-p01']){
  const body=structuredClone(fixture.summary);body.source_shards[0].snapshot_ref.tag=tag;const bad=wire(body);
  await assert.rejects(verifyRecoveredPerformance(bad.raw,bad.descriptor,fixture.at,webcrypto),/archive identity/);
 }
 const changed=structuredClone(fixture.summary);changed.source_shards[0].snapshot_ref.tag=base+'-p01';
 changed.source_shards[0].snapshot_ref.name='object-'+'f'.repeat(64)+'.z';const bad=wire(changed);
 await assert.rejects(verifyRecoveredPerformance(bad.raw,bad.descriptor,fixture.at,webcrypto),/archive identity/);
 const index=structuredClone(original.index);
 const reference={...fixture.summary.source_shards[0].snapshot_ref,tag:base+'-p01'};
 index.coverage.archived_days=[{game_date:'2026-10-01',archive_ref:reference}];
 validateProductionIndex(index);
 for(const key of ['tag','sha256']){
  const wrong=structuredClone(index);const ref=wrong.coverage.archived_days[0].archive_ref;
  ref[key]=[ref[key]];assert.throws(()=>validateProductionIndex(wrong),/archive identity/);
 }
});

test('raw-byte hash, original summary seal and duplicate JSON keys are independently checked',async()=>{
 const valid=wire(),altered=valid.raw.slice();altered[altered.length-2]^=1;
 await assert.rejects(verifyRecoveredPerformance(altered,valid.descriptor,fixture.at,webcrypto),/byte checksum/);
 const bad=wire();bad.summary.summary_id='f'.repeat(64);bad.raw=new TextEncoder().encode(canonical(bad.summary));bad.descriptor={...bad.descriptor,sha256:hash(canonical(bad.summary)),path:`sdv-recovered-performance.${hash(canonical(bad.summary))}.json`,bytes:bad.raw.byteLength};
 await assert.rejects(verifyRecoveredPerformance(bad.raw,bad.descriptor,fixture.at,webcrypto),/summary_id checksum/);
 const duplicate=canonical(fixture.summary).replace('{','{"protocol_id":"NBA-SDV-PRODUCTION-001",');const sha=hash(duplicate),raw=new TextEncoder().encode(duplicate);
 await assert.rejects(verifyRecoveredPerformance(raw,{...fixture.descriptor,path:`sdv-recovered-performance.${sha}.json`,sha256:sha,bytes:raw.length},fixture.at,webcrypto),/Duplicate production JSON key/);
});

test('v1 remains readable while v2 requires a bounded descriptor or explicit absence reason',()=>{
 validateProductionIndex(original.index);const b=frame();validateProductionIndex(b.index);
 b.index.recovered_performance=null;assert.throws(()=>validateProductionIndex(b.index),/explicit reason/);
 b.index.recovered_performance_error='No dated checkpoint is admitted in this software fixture.';validateProductionIndex(b.index);
 const oversized=frame();oversized.index.recovered_performance.bytes=RECOVERED_PERFORMANCE_MAX_BYTES+1;assert.throws(()=>validateProductionIndex(oversized.index),/descriptor/);
});

test('optional checkpoint read is byte bounded, hash verified and cached across immutable date readbacks',async()=>{
 const b=frame(),requests=[],fetcher=async url=>{requests.push(url);return b.assets.has(url)?new Response(b.assets.get(url)):new Response('',{status:404});};
 const first=await read(b,fetcher),second=await loadProductionDate(first,{gameDate:first.loaded_game_date,now:Date.parse(fixture.at),fetcher,cryptoProvider:webcrypto});
 assert.equal(first.recoveredPerformance.summary_id,fixture.summary.summary_id);assert.equal(second.recoveredPerformance,first.recoveredPerformance);assert.equal(Object.isFrozen(first.recoveredPerformance),true);
 assert.equal(requests.filter(u=>u.includes('sdv-recovered-performance.')).length,1);assert.equal(first.forecasts.length,2);assert.equal(first.loaded_counts.development_forecasts,2);
});

test('missing, oversized or checksum-invalid optional statistics preserve verified rolling originals',async()=>{
 for(const mode of ['missing','oversized','wrong-hash']){const b=frame(),before=JSON.stringify(b.pages),fetcher=async url=>{if(!url.includes('sdv-recovered-performance.'))return new Response(b.assets.get(url));if(mode==='missing')return new Response('',{status:404});if(mode==='oversized')return new Response(new Uint8Array(b.checkpoint.descriptor.bytes+1));return new Response(b.checkpoint.raw.slice().map((v,n)=>n===0?v^1:v));};
  const result=await read(b,fetcher);assert.equal(result.forecasts.length,2);assert.equal(result.recoveredPerformance,null);assert.match(result.recoveredPerformanceError,/rolling forecast records remain available/);assert.equal(JSON.stringify(b.pages),before);
 }
});

test('dated results keep per-model/date identity, DNP, pending and statistical-versus-line meanings separate',()=>{
 const checkpoint=wire(),collection={index:frame(checkpoint).index,recoveredPerformance:checkpoint.summary,recoveredPerformanceError:null};
 const html=renderRecoveredPerformance(collection,{model:'R0',category:'PTS',gameDate:'2026-10-24'});
 assert.match(html,/fixed recovery checkpoint, not live accuracy/);assert.match(html,/do not add these totals together/);
 assert.match(html,/2 retained original bundles = 2 admitted \+ 0 ineligible/);assert.match(html,/1 distinct players and 1 games/);
 assert.match(html,/1 admitted model bundles: 1 scored/);assert.match(html,/∞ · 1 zero-support/);assert.match(html,/authentic-line Over\/Under hit rate/);assert.match(html,/2026–2027 · Regular season/);assert.throws(()=>renderRecoveredPerformance(collection,{season:'2027:3'}),/display filter/);
 assert.equal((html.match(/<th scope="row">PTS/g)||[]).length,1);assert.doesNotMatch(html,/<th scope="row">REB/);
 for(const key of ['recoveredModel','recoveredCategory','recoveredDate','recoveredSeason'])assert.match(html,new RegExp('data-filter="'+key+'"'));
 const noScore=structuredClone(fixture.summary);noScore.counts.scored_grades=0;noScore.counts.dnp_grades=2;
 for(const group of noScore.groups){group.counts.scored=0;group.counts.dnp=1;for(const m of group.categories){m.n=0;m.zero_support_count=0;m.log_loss_status='UNSCORED';for(const key of ['mae','bias','mean_crps','mean_log_loss','mean_brier','interval80_coverage'])m[key]=null;}}
 const dnp=wire(noScore);validateRecoveredPerformance(dnp.summary,dnp.descriptor,fixture.at);
 const dnpHtml=renderRecoveredPerformance({index:frame(dnp).index,recoveredPerformance:dnp.summary,recoveredPerformanceError:null});assert.match(dnpHtml,/0 scored grades, 2 DNP grades/);assert.match(dnpHtml,/DNP is not zero production/);assert.doesNotMatch(dnpHtml,/∞ ·/);
});
