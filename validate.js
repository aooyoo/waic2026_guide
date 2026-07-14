const fs = require('fs');
const html = fs.readFileSync('index.html','utf8');
const m = html.match(/const DATA = (\{[\s\S]*?\});\n/);
if(!m){ console.error('DATA not found'); process.exit(1); }
const DATA = JSON.parse(m[1]);

// sanity: required fields
let badForum = DATA.forums.filter(f=>!f.name || !f.date || !f.venue).length;
let badExhib = DATA.exhibitors.filter(e=>!e.company || !e.hall || !e.industry).length;
console.log('forums:', DATA.forums.length, 'missing-fields:', badForum);
console.log('exhibitors:', DATA.exhibitors.length, 'missing-fields:', badExhib);

// simulate forum filter
function filterForums({q='',dv='',v='',tr=''}){
  return DATA.forums.filter(f=>{
    if(dv && f.date!==dv) return false;
    if(v && f.venue!==v) return false;
    if(tr && f.track!==tr) return false;
    if(q){ const hay=(f.name+' '+f.nameEn+' '+f.place+' '+f.venue+' '+f.track).toLowerCase(); if(!hay.includes(q.toLowerCase())) return false; }
    return true;
  });
}
// simulate exhibitor filter
function filterExhib({q='',h='',ind=''}){
  return DATA.exhibitors.filter(x=>{
    if(h && x.hall!==h) return false;
    if(ind && x.industry!==ind) return false;
    if(q){ const hay=(x.company+' '+x.companyEn+' '+x.industry+' '+x.subfield+' '+x.business).toLowerCase(); if(!hay.includes(q.toLowerCase())) return false; }
    return true;
  });
}
console.log('filter 算力论坛:', filterForums({tr:'算力与AI芯片'}).length);
console.log('filter 7-18:', filterForums({dv:'07-18'}).length);
console.log('search MiniMax:', filterExhib({q:'MiniMax'}).map(e=>e.company));
console.log('filter 机器人行业:', filterExhib({ind:'机器人与智能硬件'}).length);
console.log('filter 世博中心展商:', filterExhib({h:'世博中心'}).length);

// overview chart data
console.log('byTrack entries:', Object.keys(DATA.stats.byTrack).length);
console.log('byIndustry entries:', Object.keys(DATA.stats.byIndustry).length);
console.log('OK');
