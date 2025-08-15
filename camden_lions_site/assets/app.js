
async function loadJSON(file){ try{ const res = await fetch(file); if(!res.ok) throw new Error(file+' not found'); return await res.json(); } catch(e){ console.warn('Missing', file); return null; } }
function td(x){ return `<td>${x??''}</td>` }
function ths(cols){ return `<tr>${cols.map(c=>`<th>${c}</th>`).join('')}</tr>` }

(async function initIndex(){
  if(!document.getElementById('latest-season')) return;
  const seasons = await loadJSON('data/seasons.json');
  const games = await loadJSON('data/games.json');
  const el = document.getElementById('latest-season');
  const otd = document.getElementById('on-this-date');
  if(seasons && seasons.length){
    const latest = seasons.sort((a,b)=>String(b.Year).localeCompare(String(a.Year)))[0];
    el.innerHTML = `<div class="kv"><div><span class="k">Year:</span> ${latest.Year}</div><div><span class="k">Coach:</span> ${latest.Coach??''}</div><div><span class="k">Record:</span> ${latest.Record??''}</div><div><span class="k">Playoffs:</span> ${latest.Playoff??latest.PlayoffFinish??''}</div></div>`;
  } else { el.textContent = 'Add seasons.json to see the latest season.'; }
  if(games && games.length){
    const today = new Date();
    const key = (today.getMonth()+1)+'-'+today.getDate();
    const matches = games.filter(g=>{
      if(!g.Date) return false;
      const d = new Date(g.Date); if(isNaN(d)) return false;
      return (d.getMonth()+1)+'-'+d.getDate()===key;
    });
    otd.innerHTML = matches.length ? matches.slice(0,5).map(g=>`${new Date(g.Date).getFullYear()} vs ${g.Opponent} — ${g.Result??g.Score??''}`).join('<br/>') : 'No historical games on this date in the dataset.';
  } else { otd.textContent = 'Add games.json for On This Date.'; }
})();

(async function initSeasons(){
  const table = document.getElementById('seasons-table'); if(!table) return;
  const seasons = await loadJSON('data/seasons.json')||[];
  const cols = ['Year','Record','DistrictRecord','Coach','Playoff'];
  table.innerHTML = ths(cols)+seasons.map(s=>`<tr class="row-season" data-year="${s.Year}">${td(s.Year)}${td(s.Record||s.OverallRecord)}${td(s.DistrictRecord||'')} ${td(s.Coach||s.HeadCoach||'')} ${td(s.Playoff||s.PlayoffFinish||'')}</tr>`).join('');
  document.getElementById('season-search').addEventListener('input', e=>{
    const q = e.target.value.toLowerCase();
    [...table.querySelectorAll('tr.row-season')].forEach(tr=>{ tr.style.display = tr.textContent.toLowerCase().includes(q)?'':'none'; });
  });
  const years = seasons.map(s=>parseInt(String(s.Year).slice(0,4))).filter(x=>!isNaN(x));
  const decades = [...new Set(years.map(y=>Math.floor(y/10)*10))].sort((a,b)=>a-b);
  const chipsWrap = document.getElementById('decade-filters');
  decades.forEach(d=>{ const a=document.createElement('a'); a.href='#'; a.className='chip'; a.textContent=d+'s';
    a.onclick=(ev)=>{ev.preventDefault();[...table.querySelectorAll('tr.row-season')].forEach(tr=>{const y=parseInt(tr.dataset.year); tr.style.display=(y>=d && y<d+10)?'':'none';});}; chipsWrap.appendChild(a); });
  const detail = document.getElementById('season-detail');
  const games = await loadJSON('data/games.json')||[];
  table.addEventListener('click', (e)=>{
    const tr = e.target.closest('tr.row-season'); if(!tr) return;
    const year = tr.dataset.year;
    const rows = games.filter(g=>String(g.Year)===String(year)).map(g=>`<tr>${td(g.Date||'')}${td(g.Opponent||'')}${td(g.Location||g.Site||'')}${td(g.Score||g.Result||'')}</tr>`).join('');
    detail.innerHTML = `<div class="card"><div class="h2">Season ${year}</div><table class="table"><tr><th>Date</th><th>Opponent</th><th>Location</th><th>Score/Result</th></tr>${rows||''}</table></div>`;
  });
})();

(async function initPlayers(){
  const table = document.getElementById('players-table'); if(!table) return;
  const players = await loadJSON('data/players.json')||[];
  const cols = ['Player','Years','Position','PassingYds','RushingYds','ReceivingYds','TotalTD'];
  table.innerHTML = ths(cols)+players.map(p=>`<tr class="row-player" data-player="${p.Player}">${td(p.Player)}${td(p.Years||'')} ${td(p.Position||'')} ${td(p.PassingYds||'')} ${td(p.RushingYds||'')} ${td(p.ReceivingYds||'')} ${td(p.TotalTD||p.TD||'')}</tr>`).join('');
  document.getElementById('player-search').addEventListener('input', e=>{
    const q = e.target.value.toLowerCase();
    [...table.querySelectorAll('tr.row-player')].forEach(tr=>{ tr.style.display = tr.textContent.toLowerCase().includes(q)?'':'none'; });
  });
  const detail = document.getElementById('player-detail');
  table.addEventListener('click', (e)=>{
    const tr = e.target.closest('tr.row-player'); if(!tr) return;
    const name = tr.dataset.player;
    const p = players.find(x=>x.Player===name)||{};
    detail.innerHTML = `<div class="card"><div class="h2">${name}</div>
      <div class="kv"><div><span class="k">Years:</span> ${p.Years||''}</div><div><span class="k">Position:</span> ${p.Position||''}</div></div>
      <div class="grid grid-2" style="margin-top:10px">
        <div><div class="h2">Career Totals</div>
          <table class="table">${ths(['Stat','Value'])}
            <tr>${td('Passing Yds')}${td(p.PassingYds||'')}</tr>
            <tr>${td('Rushing Yds')}${td(p.RushingYds||'')}</tr>
            <tr>${td('Receiving Yds')}${td(p.ReceivingYds||'')}</tr>
            <tr>${td('Total TD')}${td(p.TotalTD||p.TD||'')}</tr>
          </table>
        </div>
        <div><div class="h2">Notes</div><p class="sub">Year-by-year breakdown available in spreadsheet-derived JSON.</p></div>
      </div></div>`;
  });
})();

(async function initRecords(){
  const career = document.getElementById('career-records'); if(!career) return;
  const careerData = await loadJSON('data/records_career.json')||[];
  const seasonData = await loadJSON('data/records_season.json')||[];
  const tdData = await loadJSON('data/records_td.json')||[];
  career.innerHTML = ths(['Category','Player','Value','Years']) + careerData.map(r=>`<tr>${td(r.Category)}${td(r.Player)}${td(r.Value)}${td(r.Years||'')}</tr>`).join('');
  document.getElementById('season-records').innerHTML = ths(['Category','Player','Year','Value']) + seasonData.map(r=>`<tr>${td(r.Category)}${td(r.Player)}${td(r.Year)}${td(r.Value)}</tr>`).join('');
  document.getElementById('td-records').innerHTML = ths(['Player','Type','Value','Years']) + tdData.map(r=>`<tr>${td(r.Player)}${td(r.Type)}${td(r.Value)}${td(r.Years||'')}</tr>`).join('');
})();

(async function initOpp(){
  const table = document.getElementById('opponents-table'); if(!table) return;
  const data = await loadJSON('data/opponents.json')||[];
  table.innerHTML = ths(['Opponent','GP','W','L','First','Recent','LargestWin','LargestLoss']) + data.map(o=>`<tr>${td(o.Opponent)}${td(o.GP||o.Games||'')} ${td(o.W||'')} ${td(o.L||'')} ${td(o.First||o.FirstMeeting||'')} ${td(o.Recent||o.MostRecent||'')} ${td(o.LargestWin||'')} ${td(o.LargestLoss||'')}</tr>`).join('');
  const search = document.getElementById('opp-search');
  search.addEventListener('input', e=>{
    const q = e.target.value.toLowerCase();
    [...table.querySelectorAll('tr')].forEach((tr,i)=>{ if(i===0) return; tr.style.display = tr.textContent.toLowerCase().includes(q)?'':'none'; });
  });
})();

(async function initCoaches(){
  const head = document.getElementById('head-coaches'); if(!head) return;
  const seasons = await loadJSON('data/seasons.json')||[];
  head.innerHTML = ths(['Year','Head Coach','Record','Playoff']) + seasons.map(s=>`<tr>${td(s.Year)}${td(s.Coach||s.HeadCoach||'')} ${td(s.Record||'')} ${td(s.Playoff||'')}</tr>`).join('');
  const asst = document.getElementById('assistant-coaches');
  const data = await loadJSON('data/assistant_coaches.json')||[];
  asst.innerHTML = ths(['Name','Years','Role']) + data.map(a=>`<tr>${td(a.Name)}${td(a.Years)}${td(a.Role||a.Roles||'')}</tr>`).join('');
})();

(async function initAwards(){
  const team = document.getElementById('team-achievements'); if(!team) return;
  const teamData = await loadJSON('data/team_achievements.json')||[];
  team.innerHTML = ths(['Year','Achievement','Notes']) + teamData.map(t=>`<tr>${td(t.Year)}${td(t.Achievement||t.Title||'')} ${td(t.Notes||'')}</tr>`).join('');
  const sup = document.getElementById('superlatives');
  const supData = await loadJSON('data/superlatives.json')||[];
  sup.innerHTML = ths(['Year','Player','Award','Notes']) + supData.map(s=>`<tr>${td(s.Year)}${td(s.Player)}${td(s.Award)}${td(s.Notes||'')}</tr>`).join('');
})();
