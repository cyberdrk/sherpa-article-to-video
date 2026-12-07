// Cost section. Measured numbers come from cost_summary.json and how_data.json, built from the run files.
// Everything else is labelled as an estimate.
(function(){
var el=document.getElementById('cost'); if(!el) return;
function m(x){return x<10?'$'+x.toFixed(2):x<1e4?'$'+Math.round(x).toLocaleString():'$'+(x/1000).toFixed(1)+'k'}
var NAMES={"04_extract":"Listing the claims","05_plan":"Planning","06_screenplay":"Screenplay, with rewrites","07_verify":"Reviewer checks","08_storyboard":"Storyboard (08)","09_voice":"Voice (09)","08c_imagery":"Images (08c)","10_render":"Render (10)"};
var PROV={"anthropic":"Anthropic (writing)","anthropic_review":"Anthropic (review)","elevenlabs":"ElevenLabs (voice)","openai":"OpenAI","google":"Google"};
 var SRC='Freelance rates: <a href="https://maverickframe.com/blog/explainer-video-cost/" target="_blank" rel="noopener">Maverickframe, 2026</a> ($1,000 to $3,000 a minute) and <a href="https://www.contentbeta.com/blog/explainer-video-cost/" target="_blank" rel="noopener">ContentBeta, 2026</a> ($950 to $2,500). Studios: <a href="https://www.yumyumvideos.com/how-much-does-animation-cost-per-minute-of-video" target="_blank" rel="noopener">Yum Yum Videos, July 2026</a> (median $9,680 for 60 seconds, 61 quotes). Upwork: <a href="https://www.upwork.com/hire/motion-graphics-designer/cost/" target="_blank" rel="noopener">$18 to $35 an hour</a>, median. At <a href="https://contra.com/s/ccPNllEO-animation" target="_blank" rel="noopener">20 to 30 hours</a> of work a finished minute of text animation, that is $360 to $1,050 a minute (estimate).';
Promise.all([fetch('cost_summary.json').then(function(r){return r.json()}).catch(function(){return {}}),
             fetch('how_data.json').then(function(r){return r.json()}).catch(function(){return {totals:{}}})]).then(function(a){
 var cs=a[0], T=(a[1]||{}).totals||{};
 var P={premium:cs.premium_per_video||0, lean:cs.lean_per_video||2.03, perVertical:cs.per_vertical||1.2};
 var MIN=3.5; // minutes in a typical video
 var S=[["n","Videos (55 cover the academy)",5,600,1,55],["lang","Languages (each extra one is priced as a full extra run)",1,6,1,1],
        ["vert","Vertical cutdowns per video (estimate)",0,6,1,0],["rate","Freelance price per finished minute ($360 on Upwork to $3,000 at an agency)",300,5000,20,1000]];
 var V={stack:"premium"};
 var h='<div class="chips" role="group" aria-label="Stack" style="display:flex;gap:8px;margin-bottom:12px">'+
   '<button type="button" data-s="premium" class="btn primary" aria-pressed="true">Premium: measured</button>'+
   '<button type="button" data-s="lean" class="btn" aria-pressed="false">Lean: estimate</button></div>';
 S.forEach(function(s){V[s[0]]=s[5];h+='<label style="display:block;margin:0 0 10px">'+s[1]+' <b id="o_'+s[0]+'" style="float:right" class="mono"></b><input type="range" style="width:100%" min="'+s[2]+'" max="'+s[3]+'" step="'+s[4]+'" value="'+s[5]+'" data-k="'+s[0]+'" aria-label="'+s[1]+'"></label>'});
 h+='<div id="cost_out" class="grid" style="grid-template-columns:repeat(auto-fill,minmax(170px,1fr));margin-top:10px"></div><p class="muted" id="cost_note" style="font-size:13px"></p><p class="sources">'+SRC+'</p>';
 // where the money went
 var st=T.spend_by_stage||{}, tot=T.spent||0, keys=Object.keys(st).sort(function(x,y){return st[y]-st[x]});
 if(keys.length){
  h+='<h3 style="margin:26px 0 6px">Where the money went in the five runs</h3><p class="muted" style="margin:0 0 10px">'+m(tot)+' in total, every attempt counted. Read from the event logs and cost files.</p>';
  h+=keys.map(function(k){var v=st[k];return '<div style="display:grid;grid-template-columns:minmax(150px,260px) 1fr 70px;gap:10px;align-items:center;margin:6px 0">'+
    '<span>'+(NAMES[k]||k)+'</span><span style="background:var(--panel2);border-radius:5px;height:12px;overflow:hidden"><i style="display:block;height:100%;width:'+Math.max(1,Math.round(100*v/tot))+'%;background:var(--accent-fill)"></i></span><span class="mono" style="text-align:right">'+m(v)+'</span></div>'}).join('');
  var pv=T.spend_by_provider||{};
  h+='<p class="muted" style="font-size:13px;margin-top:10px">By provider: '+Object.keys(pv).sort(function(x,y){return pv[y]-pv[x]}).map(function(k){return (PROV[k]||k)+' '+m(pv[k])}).join(' · ')+
     '. Images and the outside reviewers cost $0 because those accounts had no credit. Rewrites are most of the screenplay figure.</p>';
 }
 el.innerHTML=h;
 function calc(){S.forEach(function(s){var v=V[s[0]];document.getElementById('o_'+s[0]).textContent=s[0]==='rate'?'$'+v.toLocaleString():v});
  var base=V.stack==='premium'?P.premium:P.lean, per=base*V.lang+V.vert*V.lang*P.perVertical,
      all=per*V.n, hand=V.rate*MIN*V.n*V.lang*(1+0.25*V.vert);
  var tiles=[[m(per),'per video'],[m(all),'for '+V.n+' videos'],[m(hand),'by a freelancer, same '+V.n],['Animatic','these samples are voiced animatics; a freelance quote buys a finished film']];   // a multiple would compare unlike things
  document.getElementById('cost_out').innerHTML=tiles.map(function(t){return '<div class="card"><div style="font-size:24px;font-weight:700;color:var(--accent)">'+t[0]+'</div><div class="muted" style="font-size:12px">'+t[1]+'</div></div>'}).join('');
  document.getElementById('cost_note').textContent=(V.stack==='premium'?'Measured on the five sample runs. ':'Lean is an estimate, the same as "Cheapest" in the panel below: a cheaper writing model, code checks only, the free voice, no images. ')+
   'Freelance prices assume 3.5 minutes a video. Each extra language is priced as one more full run. Vertical cutdowns are estimates.';}
 el.addEventListener('input',function(e){var k=e.target.dataset.k;if(k){V[k]=+e.target.value;calc()}});
 el.querySelectorAll('[data-s]').forEach(function(b){b.onclick=function(){V.stack=b.dataset.s;el.querySelectorAll('[data-s]').forEach(function(x){var on=x===b;x.className='btn'+(on?' primary':'');x.setAttribute('aria-pressed',on)});calc()}});
 calc();});})();
