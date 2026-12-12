import {utcMicros} from './research.mjs';

export const GAME_RESEARCH_MAX_BYTES = 1024 * 1024;
const SHA = /^[a-f0-9]{64}$/;
const ID = /^[1-9][0-9]{0,17}$/;
const NAME = /^[A-Z0-9][A-Z0-9._-]{0,79}$/;
const METHODS = Object.freeze({
  G0: 'Season scoring and opponent allowance',
  G1: 'Possession-adjusted efficiency',
  G2: 'Season and last ten games',
  G3: 'Contemporaneous market',
  HOME_CONTROL: 'Always pick the home team',
  WIN_RATE_CONTROL: 'Earlier team winning percentage',
});
const POINTS_METHODS = ['G0', 'G1', 'G2'];
const STATES = {
  SCHEDULED: 'Scheduled in retained source',
  IN_PROGRESS: 'In progress in retained source',
  FINAL: 'Final in retained source',
  POSTPONED: 'Postponed',
  CANCELLED: 'Cancelled',
  UNVERIFIED: 'Status unverified',
};
const fields = (row, list) => row && typeof row === 'object' && !Array.isArray(row)
  && Object.keys(row).sort().join(',') === [...list].sort().join(',');
const text = value => typeof value === 'string' && value.trim() === value && value.length > 0 && value.length <= 300;
const token = (value, pattern) => typeof value === 'string' && pattern.test(value);
const whole = (value, min, max) => Number.isInteger(value) && min <= value && value <= max;
const score = value => typeof value === 'number' && Number.isFinite(value) && 0 <= value && value <= 300;
const require = (condition, message) => {if (!condition) throw new Error(message);};
const escape = value => String(value).replace(/[&<>"']/g, char => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'}[char]));
const number = value => String(Number(value.toFixed(2)));
const calendar = new Intl.DateTimeFormat('en-CA', {
  timeZone:'America/Chicago', year:'numeric', month:'2-digit', day:'2-digit', hour:'2-digit', minute:'2-digit',
  hourCycle:'h23', timeZoneName:'short',
});
const utcDisplay = new Intl.DateTimeFormat('en-GB', {
  timeZone:'UTC', year:'numeric', month:'short', day:'2-digit', hour:'2-digit', minute:'2-digit', hourCycle:'h23',
});
const centralParts = at => Object.fromEntries(calendar.formatToParts(new Date(at)).map(part => [part.type, part.value]));
export function gameCentralDate(at) {
  const {year, month, day} = centralParts(at);
  return `${year}-${month}-${day}`;
}
function validDay(at) {
  return typeof at === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(at) && Number.isFinite(Date.parse(at))
    && new Date(at).toISOString().slice(0, 10) === at;
}
function winningTeam(game, home, away) {
  return home === away ? null : home > away ? game.home.id : game.away.id;
}

export function validateGameResearchDescriptor(value, publishedAt) {
  require(fields(value, ['path','sha256','generated_at','bytes','status','retained','error'])
    && token(value.sha256, SHA) && value.path === `nba-games.${value.sha256}.json`
    && whole(value.bytes, 1, GAME_RESEARCH_MAX_BYTES) && value.status === 'GAME_RESEARCH_ONLY'
    && typeof value.retained === 'boolean' && (value.retained ? text(value.error) : value.error === null)
    && utcMicros(value.generated_at) <= utcMicros(publishedAt), 'Invalid game research asset descriptor.');
  return value;
}

function validateMethod(method, game, generated, ids, names) {
  require(fields(method, ['method','version','protocol_id','evidence_lane','cutoff_at','issued_at','independently_verified_at',
    'id','projected_home','projected_away','winner','history_games','win_probability','blowout_probability'])
    && typeof method.method === 'string' && Object.hasOwn(METHODS, method.method) && method.method !== 'G3'
    && !names.has(method.method) && token(method.id, SHA) && !ids.has(method.id) && text(method.version)
    && token(method.protocol_id, NAME) && method.evidence_lane === 'INDEPENDENTLY_WITNESSED_RESEARCH'
    && method.win_probability === null && method.blowout_probability === null
    && fields(method.history_games, ['home', 'away']) && whole(method.history_games.home, 0, 150)
    && whole(method.history_games.away, 0, 150), 'Invalid witnessed game method.');
  const cutoff = utcMicros(method.cutoff_at), issue = utcMicros(method.issued_at), proof = utcMicros(method.independently_verified_at);
  require(cutoff <= issue && issue <= proof && proof < utcMicros(game.scheduled_at) && proof <= generated,
    'Game forecast or independent verification missed its original pregame window.');
  if (POINTS_METHODS.includes(method.method)) {
    require(score(method.projected_home) && score(method.projected_away)
      && method.winner === winningTeam(game, method.projected_home, method.projected_away)
      && Math.min(method.history_games.home, method.history_games.away) >= (method.method === 'G2' ? 10 : 1),
      'Game score, winner direction or required earlier history differs.');
  } else {
    require(method.projected_home === null && method.projected_away === null
      && [null, game.home.id, game.away.id].includes(method.winner), 'Winner control contains an invalid score or team.');
    if (method.method === 'HOME_CONTROL') {
      require(method.winner === game.home.id && method.history_games.home === 0 && method.history_games.away === 0,
        'Always-home control changed its decision.');
    } else {
      require(Math.min(method.history_games.home, method.history_games.away) >= 1,
        'Earlier winning percentage requires earlier games for both teams.');
    }
  }
  ids.add(method.id);
  names.add(method.method);
}
function validateEntry(game, date, generated, events, methods, finals) {
  require(fields(game, ['event_id','season','scheduled_at','home','away','state','reason','methods','unavailable','final','market'])
    && token(game.event_id, ID) && !events.has(game.event_id) && whole(game.season, 2000, 2100)
    && ['home','away'].every(side => fields(game[side], ['id','name']) && token(game[side].id, ID) && text(game[side].name))
    && game.home.id !== game.away.id && typeof game.state === 'string' && Object.hasOwn(STATES, game.state) && text(game.reason)
    && game.market === null && Array.isArray(game.methods) && game.methods.length <= 5, 'Invalid game inventory entry.');
  const start = utcMicros(game.scheduled_at);
  require(gameCentralDate(game.scheduled_at) === date, 'Game belongs to a different Central date.');
  if (['IN_PROGRESS', 'FINAL'].includes(game.state)) require(start <= generated, 'Future game cannot have a completed playing status.');
  const available = new Set();
  for (const method of game.methods) validateMethod(method, game, generated, methods, available);
  require(fields(game.unavailable, Object.keys(METHODS).filter(key => !available.has(key)))
    && Object.values(game.unavailable).every(text), 'Game methods omit a missing-evidence explanation.');
  if (game.final !== null) {
    const final = game.final;
    require(game.state === 'FINAL' && fields(final, ['home','away','observed_at','revision','periods'])
      && whole(final.home, 1, 300) && whole(final.away, 1, 300) && final.home !== final.away && whole(final.periods, 4, 20)
      && token(final.revision, SHA) && !finals.has(final.revision)
      && start <= utcMicros(final.observed_at) && utcMicros(final.observed_at) <= generated, 'Invalid verified game final.');
    finals.add(final.revision);
  }
  events.add(game.event_id);
}
export function validateGameResearchAsset(asset, publishedAt) {
  require(fields(asset, ['schema_version','league','generated_at','days'])
    && asset.schema_version === 'nba-game-research-public-v1' && asset.league === 'NBA'
    && Array.isArray(asset.days) && asset.days.length <= 366, 'Invalid game research asset.');
  const generated = utcMicros(asset.generated_at);
  require(generated <= utcMicros(publishedAt), 'Game research was generated after publication.');
  const dates = new Set(), events = new Set(), methods = new Set(), finals = new Set();
  for (const day of asset.days) {
    require(fields(day, ['central_date','schedule_observed_at','expected_games','entries']) && validDay(day.central_date)
      && !dates.has(day.central_date) && whole(day.expected_games, 0, 32) && Array.isArray(day.entries)
      && day.entries.length === day.expected_games && utcMicros(day.schedule_observed_at) <= generated,
      'Game day omits schedule coverage or has an invalid observation clock.');
    for (const game of day.entries) validateEntry(game, day.central_date, generated, events, methods, finals);
    dates.add(day.central_date);
  }
  return asset;
}

export function gradeGameMethod(game, method) {
  if (['POSTPONED','CANCELLED','UNVERIFIED'].includes(game.state) || !game.final) return null;
  const {home, away} = game.final;
  const winner = winningTeam(game, home, away);
  const grade = {winner: method.winner === null ? 'ABSTAIN' : method.winner === winner ? 'WIN' : 'LOSS',
    selected_home: method.winner === game.home.id, selected_away: method.winner === game.away.id};
  if (method.projected_home === null) return grade;
  const homeError = method.projected_home - home, awayError = method.projected_away - away;
  return {...grade, home_error: homeError, away_error: awayError, margin_error: homeError - awayError,
    total_error: homeError + awayError};
}
function errorMetrics(items) {
  const mean = (transform) => items.reduce((sum, item) => sum + transform(item), 0) / items.length;
  return items.length ? {mae:mean(Math.abs),rmse:Math.sqrt(mean(item => item * item)),bias:mean(item => item)} : null;
}
function directionalSummary(graded, side) {
  const values = graded.filter(grade => grade[`selected_${side}`]);
  return {won:values.filter(grade => grade.winner === 'WIN').length,total:values.length};
}
export function summarizeGameMethods(days, {matched = false} = {}) {
  const games = days.flatMap(day => day.entries);
  const identity = method => JSON.stringify([method.protocol_id, method.method, method.version, method.evidence_lane]);
  const versions = new Map(games.flatMap(game => game.methods.map(method => [identity(method), method])));
  return [...versions].map(([id, exemplar]) => {
    const select = game => game.methods.find(method => identity(method) === id);
    const related = [...versions].filter(([,method]) => method.protocol_id === exemplar.protocol_id
      && method.evidence_lane === exemplar.evidence_lane).map(([key]) => key);
    const population = matched ? games.filter(game => game.final
      && related.every(key => game.methods.some(method => identity(method) === key))) : games;
    const present = population.flatMap(game => {
      const method = select(game);
      return method ? [[game, method]] : [];
    });
    const graded = present.map(([game, method]) => gradeGameMethod(game, method)).filter(Boolean);
    const won = graded.filter(row => row.winner === 'WIN').length, lost = graded.filter(row => row.winner === 'LOSS').length;
    const allHit = days.filter(day => day.entries.length && day.entries.length === day.expected_games && day.entries.every(game => {
      if (!population.includes(game)) return false;
      const method = select(game);
      return method && gradeGameMethod(game, method)?.winner === 'WIN';
    })).length;
    const pointGrades = graded.filter(row => Object.hasOwn(row, 'home_error'));
    return {method:exemplar.method,version:exemplar.version,protocol_id:exemplar.protocol_id,
      covered:present.length,population:population.length,final:graded.length,won,lost,
      abstained:graded.length-won-lost,accuracy:won+lost ? won/(won+lost) : null,
      home_winners:directionalSummary(graded,'home'),away_winners:directionalSummary(graded,'away'),
      points:errorMetrics(pointGrades.flatMap(row => [row.home_error, row.away_error])),
      margin:errorMetrics(pointGrades.map(row => row.margin_error)),total:errorMetrics(pointGrades.map(row => row.total_error)),
      full_slates_correct:allHit};
  });
}

function localTime(value) {
  const {year, month, day, hour, minute, timeZoneName} = centralParts(value);
  return `${year}-${month}-${day} ${hour}:${minute} ${timeZoneName}`;
}
const utcTime = value => `${utcDisplay.format(new Date(value))} UTC`;
function time(value) {
  return `<time title="${escape(value)}" datetime="${escape(value)}">${escape(utcTime(value))}</time>`;
}
function methodRow(game, method) {
  const grade = gradeGameMethod(game, method);
  const winner = method.winner === null ? 'Abstain' : method.winner === game.home.id ? game.home.name : game.away.name;
  const withPoints = method.projected_home !== null;
  return `<tr><th scope="row">${escape(METHODS[method.method])}<span class="cell-sub">${escape(method.method)} · ${escape(method.version)}</span><span class="cell-sub">Issued ${time(method.issued_at)}</span></th>
    <td>${withPoints ? `${number(method.projected_away)}–${number(method.projected_home)}` : 'Unavailable'}</td>
    <td>${escape(winner)}</td><td>${withPoints ? number(method.projected_home - method.projected_away) : '—'}</td>
    <td>${withPoints ? number(method.projected_home + method.projected_away) : '—'}</td>
    <td>${grade ? {WIN:'Correct',LOSS:'Incorrect',ABSTAIN:'Abstained'}[grade.winner] : 'Pending'}${grade && withPoints
      ? `<span class="cell-sub">Score errors ${number(grade.away_error)} / ${number(grade.home_error)}. Margin ${number(grade.margin_error)}. Total ${number(grade.total_error)}.</span>` : ''}</td></tr>`;
}
function renderGame(game, selectedEvent, playerPanel) {
  const matchup = `${game.away.name} at ${game.home.name}`;
  return `<article class="panel game-research-card">
    <div class="panel-heading"><div><h3>${escape(matchup)}</h3><p>${escape(localTime(game.scheduled_at))} · ${time(game.scheduled_at)}</p></div><span class="pill neutral">${STATES[game.state]}</span></div>
    <p>${escape(game.reason)}</p>
    ${game.final ? `<p><strong>Verified final ${game.final.away}–${game.final.home}</strong> · ${game.final.periods > 4 ? `${game.final.periods-4} OT period${game.final.periods>5?'s':''}` : 'Regulation'} · Observed ${time(game.final.observed_at)}</p>` : '<p>Verified final score unavailable.</p>'}
    ${game.methods.length ? `<div class="table-wrap"><table class="game-method-table"><caption class="sr-only">${escape(matchup)} research method predictions</caption>
    <thead><tr><th scope="col">Method</th><th scope="col">Away–home score</th><th scope="col">Winner</th><th scope="col">Home margin</th><th scope="col">Total</th><th scope="col">Statistical grade</th></tr></thead>
    <tbody>${game.methods.map(method => methodRow(game, method)).join('')}</tbody></table></div>` : ''}
    <details class="forecast-details"><summary>Method availability and original receipts</summary>
      <p>NBA event <code>${escape(game.event_id)}</code> · Home ID <code>${escape(game.home.id)}</code> · Away ID <code>${escape(game.away.id)}</code>${game.final ? ` · Final evidence <code>${escape(game.final.revision)}</code>` : ''}</p>
      <ul class="plain-list">${game.methods.map(method => `<li><strong>${escape(method.method)}</strong> · Input cutoff ${time(method.cutoff_at)} · Issued ${time(method.issued_at)} · Independent readback ${time(method.independently_verified_at)} · Earlier games ${method.history_games.away} away team / ${method.history_games.home} home team · ${escape(method.protocol_id)} <code>${escape(method.id)}</code></li>`).join('')}
      ${Object.entries(game.unavailable).map(([id, reason]) => `<li><strong>${escape(METHODS[id])}</strong> · ${escape(reason)}</li>`).join('')}</ul>
      <p>Sportsbook spread, game total and prices unavailable. Win and blowout probabilities unavailable.</p>
    </details>
    ${selectedEvent === game.event_id
      ? `<section class="game-player-selection"><h4>Player forecasts</h4>${playerPanel(game)}
         <button class="button secondary" type="button" data-game-event="">Close player forecasts</button></section>`
      : `<button class="button dark game-player-button" type="button" data-game-event="${escape(game.event_id)}">Open player forecasts</button>`}
  </article>`;
}
function showPercent(value) {
  return value === null ? '—' : `${number(100*value)}%`;
}
const sideAccuracy = value => value.total ? `${value.won}/${value.total} (${showPercent(value.won/value.total)})` : '—';
const fmtError = value => value ? `${number(value.mae)} / ${number(value.rmse)} / ${number(value.bias)}` : '—';
function metrics(days, matched) {
  const summaries = summarizeGameMethods(days,{matched});
  if (!summaries.some(row => row.population > 0)) return '<p>No eligible matched game results are available in this period.</p>';
  return `<div class="table-wrap"><table class="game-performance-table"><caption class="sr-only">${matched?'Head-to-head on shared final games':'Available games by method'}</caption>
    <thead><tr><th scope="col">Method</th><th scope="col">Coverage</th><th scope="col">Graded winner</th><th scope="col">Home picks</th><th scope="col">Away picks</th><th scope="col">Score errors</th><th scope="col">Margin errors</th><th scope="col">Total errors</th><th scope="col">Complete slates won</th></tr></thead>
    <tbody>${summaries.filter(m=>m.population>0).map(m => `<tr><th scope="row">${escape(m.method)}<span class="cell-sub">${escape(m.version)} · ${escape(m.protocol_id)}</span></th><td>${m.covered}/${m.population}</td><td>${m.won} correct · ${m.lost} incorrect · ${m.abstained} abstain (${showPercent(m.accuracy)})</td><td>${sideAccuracy(m.home_winners)}</td><td>${sideAccuracy(m.away_winners)}</td><td>${fmtError(m.points)}</td><td>${fmtError(m.margin)}</td><td>${fmtError(m.total)}</td><td>${m.full_slates_correct}</td></tr>`).join('')}</tbody></table></div>`;
}
function periodDays(days, date, period) {
  if (period === 'day') return days.filter(day => day.central_date === date);
  if (period === 'month') return days.filter(day => day.central_date.slice(0,7) === date.slice(0,7));
  if (period === 'season') {
    const season = new Set(days.find(day => day.central_date === date)?.entries.map(game => game.season));
    return days.map(day => ({...day,entries:day.entries.filter(game => season.has(game.season))})).filter(day => day.entries.length);
  }
  const selected = new Date(date), offset = (selected.getUTCDay()+6)%7;
  const monday = selected.getTime()-offset*86400000;
  return days.filter(day => monday <= Date.parse(day.central_date) && Date.parse(day.central_date) < monday + 7*86400000);
}
function options(items, selected) {
  return items.map(([value,label]) => `<option value="${escape(value)}" ${value===selected?'selected':''}>${escape(label)}</option>`).join('');
}
const PERIODS = [['day','Daily'],['week','Weekly'],['month','Monthly'],['season','Season']];
export function renderGameResearch(asset, {gameDate='', gamePeriod='day', selectedEvent='', error=null, now=Date.now(), playerPanel=()=>''} = {}) {
  if (!asset) return `<section class="panel"><h2>Game research unavailable</h2><p>${escape(error || 'No verified game slate or team forecast asset is available in this publication.')}</p></section>`;
  const dates = asset.days.map(day => day.central_date).sort().reverse(), today = gameCentralDate(now);
  const selected = dates.includes(gameDate) || gameDate===today ? gameDate : today;
  const day = asset.days.find(row => row.central_date === selected);
  const period = PERIODS.some(([name]) => name === gamePeriod) ? gamePeriod : 'day';
  const performance = periodDays(asset.days,selected,period);
  const choices = [...new Set([today, ...dates])].sort().reverse().map(date => [date,date===today?`${date} · Today`:date]);
  return `<section class="panel"><div class="panel-heading"><div><h2>${selected===today ? "Today's games" : "Games for "+escape(selected)}</h2><p>Schedule date in America/Chicago.</p></div></div>
    <div class="game-research-controls"><label class="filter-label">Central game date<select data-filter="gameDate">${options(choices, selected)}</select></label>
    <label class="filter-label">Performance period<select data-filter="gamePeriod">${options(PERIODS, period)}</select></label></div>
    ${day ? `<p>${day.expected_games} scheduled game records · ${day.entries.filter(game=>game.methods.some(row=>POINTS_METHODS.includes(row.method))).length} with a witnessed score projection. Schedule observed ${time(day.schedule_observed_at)}.</p>`
    : '<p>No verified schedule coverage for this Central date in the current publication.</p>'}</section>
    ${day?.entries.slice().sort((a,b)=>Date.parse(a.scheduled_at)-Date.parse(b.scheduled_at) || a.event_id.localeCompare(b.event_id)).map(game=>renderGame(game,selectedEvent,playerPanel)).join('') || ''}
    <section class="panel"><h2>Game performance · ${escape(PERIODS.find(([id])=>id===period)[1])}</h2>
      <p>Scores are statistical research. Error columns show MAE / RMSE / signed bias. Coverage counts game records, including explicit misses.</p>
      ${metrics(performance,false)}
      <details class="forecast-details"><summary>Head-to-head on shared verified finals</summary><p>Each protocol and evidence lane uses the exact games with a verified final and every listed method version.</p>${metrics(performance,true)}</details>
      <p>Favorite and underdog, spreads, game totals, market prices, probability scores and blowout calibration require their own admitted observations.</p>
      <p>Schedule and result data come from <a href="https://github.com/sportsdataverse/sportsdataverse-data" rel="noopener noreferrer">SportsDataverse's ESPN/hoopR-derived releases</a> under the publisher-stated <a href="https://creativecommons.org/licenses/by/4.0/" rel="noopener noreferrer">CC BY 4.0 license</a>. The Lab normalizes the schedule, reconciles final scores with player totals, and computes research forecasts and statistical grades.</p>
    </section>`;
}
