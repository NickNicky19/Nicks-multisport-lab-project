// Synthetic software fixtures only. No issued forecasts or source captures.
import assert from 'node:assert/strict';
import test from 'node:test';
import {webcrypto} from 'node:crypto';
import {gameCentralDate, gradeGameMethod, renderGameResearch, summarizeGameMethods, validateGameResearchAsset,
  validateGameResearchDescriptor} from '../game-research.mjs';
import {loadSnapshot} from '../snapshot.mjs';
import {canonical, hash, typedFixture} from './fixtures.mjs';

const generated = '2026-12-09T04:00:00.000000Z';
const earlier = '2026-12-08T22:00:00.000000Z';
const start = '2026-12-09T00:00:00.000000Z';
const methods = ['G0','G1','G2','G3','HOME_CONTROL','WIN_RATE_CONTROL'];
const why = 'Unavailable in this synthetic software case.';
const fixtureId = char => char.repeat(64);

function method(id='G0', replacements={}) {
  return {
    method:id,version:'game-zero-fit-v1',protocol_id:'NBA-SYNTHETIC-TEST',evidence_lane:'INDEPENDENTLY_WITNESSED_RESEARCH',
    cutoff_at:earlier,issued_at:'2026-12-08T22:15:00.000000Z',independently_verified_at:'2026-12-08T22:16:00.000000Z',
    id:fixtureId({G0:'a',G1:'b',G2:'c',HOME_CONTROL:'d',WIN_RATE_CONTROL:'e'}[id]),
    projected_home:110.5,projected_away:106,winner:'2',
    history_games:{home:11,away:12},win_probability:null,blowout_probability:null,...replacements,
  };
}
function game(rows=[method()], replacements={}) {
  return {
    event_id:'12345',season:2027,scheduled_at:start,
    home:{id:'2',name:'Eastern Owls'},away:{id:'1',name:'Coastal Owls'},
    state:'FINAL',reason:'Synthetic evidence only.',
    methods:rows,unavailable:Object.fromEntries(methods.filter(id=>!rows.some(row=>row.method===id)).map(id=>[id,why])),
    final:{home:120,away:119,observed_at:'2026-12-09T03:00:00.000000Z',revision:fixtureId('f'),periods:5},
    market:null,...replacements,
  };
}
function day(entries=[game()], central_date='2026-12-08') {
  return {central_date,expected_games:entries.length,entries,schedule_observed_at:earlier};
}
const asset = (days=[day()]) => ({schema_version:'nba-game-research-public-v1',league:'NBA',generated_at:generated,days});
function descriptor(value) {
  const sha = hash(value);
  return {path:`nba-games.${sha}.json`,sha256:sha,generated_at:value.generated_at,bytes:Buffer.byteLength(canonical(value)),
    status:'GAME_RESEARCH_ONLY',retained:false,error:null};
}
function transport(value, change=()=>{}) {
  const {manifest, sport} = typedFixture();
  manifest.schema_version=8;
  manifest.published_at=generated;
  for (const channel of ['pros004','display','offers','paired_research','daily_research','production_research']) {
    manifest[channel]=null;
    manifest[`${channel}_error`]='Synthetic legacy publication channel absent.';
  }
  manifest.game_research=descriptor(value);
  manifest.game_research_error=null;
  const files = new Map([[manifest.sports[0].path,canonical(sport)],[manifest.game_research.path,canonical(value)]]);
  change(manifest, files);
  delete manifest.snapshot_id;
  manifest.snapshot_id=hash(manifest);
  files.set('manifest.json',canonical(manifest));
  return async url => {
    const raw = files.get(url.replace('./data/',''));
    return raw===undefined ? new Response('',{status:404}) : new Response(raw);
  };
}

test('complete Central slate and exact pre-tip evidence clocks', () => {
  const fixture = asset();
  assert.equal(gameCentralDate(start),'2026-12-08');
  assert.equal(validateGameResearchAsset(fixture,generated),fixture);
  assert.equal(validateGameResearchDescriptor(descriptor(fixture),generated).retained,false);
  for (const change of [
    f=>f.days[0].central_date='2026-12-09',
    f=>f.days[0].central_date='2026-11-31',
    f=>f.days[0].expected_games=13,
    f=>f.days[0].schedule_observed_at='2026-12-09T04:00:00.000001Z',
    f=>f.days.push(structuredClone(f.days[0])),
    f=>f.days[0].entries[0].home.id='1',
    f=>f.days[0].entries[0].state=['FINAL'],
    f=>f.days[0].entries[0].methods[0].method=['G0'],
    f=>f.days[0].entries[0].methods[0].independently_verified_at=start,
    f=>f.days[0].entries[0].methods[0].issued_at='2026-12-08T22:16:00.000001Z',
    f=>f.days[0].entries[0].methods[0].home_probability=.9,
    f=>f.days[0].entries[0].methods[0].winner='1',
    f=>f.days[0].entries[0].methods[0].win_probability=.6,
    f=>delete f.days[0].entries[0].unavailable.G3,
    f=>f.days[0].entries[0].market={spread:3.5},
    f=>f.days[0].entries[0].final.away=120,
    f=>f.days[0].entries[0].final.periods=3,
    f=>f.days[0].entries[0].final.observed_at=earlier,
  ]) {
    const copy=structuredClone(fixture);
    change(copy);
    assert.throws(()=>validateGameResearchAsset(copy,generated));
  }
  assert.throws(()=>validateGameResearchAsset(asset([day([game([method('G2',{history_games:{home:9,away:15}})])])]),generated));
  assert.throws(()=>validateGameResearchDescriptor({...descriptor(fixture),path:'../other.json'},generated));
});

test('OT final preserves margin sign, score ties, pending grades and winner-only controls', () => {
  const ab = method('G1',{projected_home:106,projected_away:106,winner:null});
  const home = method('HOME_CONTROL',{projected_home:null,projected_away:null,winner:'2',history_games:{home:0,away:0}});
  const matched = game([method(),ab,home]);
  validateGameResearchAsset(asset([day([matched])]),generated);
  assert.deepEqual(gradeGameMethod(matched,matched.methods[0]),{winner:'WIN',selected_home:true,selected_away:false,
    home_error:-9.5,away_error:-13,margin_error:3.5,total_error:-22.5});
  assert.equal(gradeGameMethod(matched,ab).winner,'ABSTAIN');
  assert.equal(gradeGameMethod(matched,home).home_error,undefined);
  assert.equal(gradeGameMethod(game([method()],{state:'POSTPONED', final:null}),method()),null);
  const revised = {...matched,final:{...matched.final,home:119,away:120,revision:fixtureId('2')}};
  assert.equal(gradeGameMethod(revised,home).winner,'LOSS');
  assert.equal(gradeGameMethod(matched,home).winner,'WIN');
});

test('denominators retain all slate entries, common finals are matched, model versions separate', () => {
  const a = game([method(),method('G1')]);
  const b = game([method('G0',{id:fixtureId('3')})],{event_id:'12346',state:'SCHEDULED',final:null});
  const c = game([method('G0',{id:fixtureId('6'),version:'game-next-v2',issued_at:'2026-12-08T22:30:00.000000Z',
    independently_verified_at:'2026-12-08T22:31:00.000000Z'})],{event_id:'12347',scheduled_at:'2026-12-08T22:35:00.000000Z',
    final:{...a.final,revision:fixtureId('7')}});
  const days=[day([a,b,c])];
  validateGameResearchAsset(asset(days),generated);
  const own = summarizeGameMethods(days);
  assert.deepEqual(own.map(row=>[row.method,row.covered,row.population,row.final,row.full_slates_correct]),
    [['G0',2,3,1,0],['G1',1,3,1,0],['G0',1,3,1,0]]);
  // Different versions of a single method are never silently pooled or labeled head-to-head.
  assert.equal(summarizeGameMethods(days,{matched:true}).every(row=>row.population===0),true);
  assert.equal(summarizeGameMethods([day([a,b])],{matched:true})[0].final,1);
  assert.equal(summarizeGameMethods([day([a])])[0].full_slates_correct,1);
  assert.equal(summarizeGameMethods([{...day([a]),expected_games:2}])[0].full_slates_correct,0);
});

test('matchup, UTC and Central dates, issue time, final grade and unavailable evidence render', () => {
  const html = renderGameResearch(asset(),{gameDate:'2026-12-08',gamePeriod:'season',selectedEvent:'12345',
    now:Date.parse(generated),playerPanel:()=>'<p>Verified player test panel</p>'});
  assert.match(html,/Coastal Owls at Eastern Owls/);
  assert.match(html,/2026-12-08 18:00 CST/);
  assert.match(html,/datetime="2026-12-09T00:00:00.000000Z"/);
  assert.match(html,/Issued .*datetime="2026-12-08T22:15:00.000000Z"/);
  assert.match(html,/Verified final 119–120/);
  assert.match(html,/Correct<span.*Margin 3.5/);
  assert.match(html,/Game performance · Season/);
  assert.match(html,/Win and blowout probabilities unavailable/);
  assert.match(html,/Verified player test panel/);
  assert.doesNotMatch(renderGameResearch(asset(),{gameDate:'2026-12-08',now:Date.parse(generated)}),/Verified player test panel/);
  assert.match(renderGameResearch(null,{error:'Integrity <problem>'}),/Integrity &lt;problem&gt;/);
});

test('manifest-8 verifies exact game asset, isolates errors, and preserves other publication channels', async () => {
  const value = asset();
  const loaded=await loadSnapshot(transport(value),webcrypto);
  assert.equal(loaded.errors.length,0);
  assert.equal(loaded.gameResearchError,null);
  assert.deepEqual(loaded.gameResearch,value);
  for (const changes of [
    (m,files)=>files.set(m.game_research.path,'{}'),
    m=>m.game_research.bytes++,
    m=>m.game_research.path='../forbidden.json',
  ]) {
    const output=await loadSnapshot(transport(value,changes),webcrypto);
    assert.equal(output.sports.length,1);
    assert.equal(output.gameResearch,null);
    assert.match(output.gameResearchError,/size|checksum|descriptor/);
  }
  const late=asset([day([game([method('G0',{independently_verified_at:start})])])]);
  const invalid=await loadSnapshot(transport(late),webcrypto);
  assert.equal(invalid.gameResearch,null);
  assert.match(invalid.gameResearchError,/pregame window/);
  const duplicate=await loadSnapshot(transport(value,(manifest,files)=>{
    const raw=canonical(value).replace('{','{"league":"NBA",');
    const sha=hash(raw);
    manifest.game_research={...manifest.game_research,path:`nba-games.${sha}.json`,sha256:sha,bytes:Buffer.byteLength(raw)};
    files.set(manifest.game_research.path,raw);
  }),webcrypto);
  assert.equal(duplicate.gameResearch,null);
  assert.match(duplicate.gameResearchError,/Duplicate production JSON key/);
  const missing=await loadSnapshot(transport(value,m=>{m.game_research=null;m.game_research_error='No reviewed game source.';}),webcrypto);
  assert.equal(missing.gameResearch,null);
  assert.equal(missing.gameResearchError,'No reviewed game source.');
});
