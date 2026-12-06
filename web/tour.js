// Site tour: a guided walk across every page, one step at a time. Start with ?tour=1 or the Tour button.
(function(){
var STEPS=[
 {p:"index.html",s:"h1",t:"What this is",b:"Paste any Sherpa academy article. The agent writes a cited screenplay, checks every line against the article, draws a storyboard and renders a video. Two minutes, fourteen steps."},
 {p:"index.html",s:"#samples",t:"Five sample videos",b:"Voiced animatics, one per academy module, from 3:07 to 6:14. Each card links to the video, screenplay, storyboard, a replay of the run and its report card. Gold contract, the money article, comes first."},
 {p:"index.html",s:"#run",t:"Run it live",b:"Paste an article and the demo passcode. A run takes about 45 minutes of machine time and pauses for a person to approve the script and storyboard, and again for the final cut. Articles with money figures add a third pause."},
 {p:"index.html",s:"#cost-sec",t:"Cost",b:"$5.66 a video, measured, every retry included. A freelancer charges at least $3,500 for a 3.5-minute video. The bars show where each dollar went; sources are linked."},
 {p:"index.html",s:"#build",t:"Price it yourself",b:"Pick one tool per stage and compare cost, setup time and the weakest link. This is how the build's tools were chosen."},
 {p:"how.html",s:"#pipeline",t:"How it works",b:"Fifteen stages, each with an owner. Code handles what must be exact, models handle judgement, and a person decides where a mistake is expensive. Click any stage."},
 {p:"how.html",s:"#sentence",t:"How a fact is checked",b:"A real line from the Gold script passed every code check but was invented. The reviewer caught it and it was cut. Step through it."},
 {p:"how.html",s:"#decisions",t:"Key decisions, ranked",b:"Twelve decisions, ranked by impact. Each shows the option rejected, the evidence, and its basis: Pocket FM guidance, measurement, risk control or cost."},
 {p:"how.html",s:"#journey",t:"How I went about it",b:"Three days, 1 to 3 December: what was built, what was corrected, and where the plan changed after Pocket FM's answers."},
 {p:"references.html",s:"#picks",t:"Reference videos",b:"Six videos, chosen with vidIQ data, set the rules: pace, first step by 0:30, chapters and recaps. Each title opens the video."},
 {p:"references.html",s:"#numbers",t:"How the samples compare",b:"Four of the five samples reach the first step faster than the best reference, at 0:14. They hold each frame too long; that is the next fix."},
 {p:"track.html?run=s02_gold",s:"#guide",t:"Watch a real run",b:"The Gold run, replayed step by step: failed checks, rewrites, approvals and fallbacks. Use Next or the arrow keys."},
 {p:"report.html",s:"#tally",t:"Report cards",b:"Each video graded against the brief: pass, partial, fail or not run, with the source of every target. It also lists what the storyboard specifies but the renderer does not yet make."},
 {p:"note.html",s:".notehead",t:"The note",b:"The summary for decision-makers: the answer, the context, the decisions and the results. The PDF button is at the top of the page and in the top bar."}
];
var KEY="a2v-tour-step";
var ME=document.currentScript&&document.currentScript.src||"",BASE=ME?ME.replace(/tour\.js(\?.*)?$/,""):"";
function get(){try{var v=localStorage.getItem(KEY);return v===null?null:+v}catch(e){return null}}
function set(v){try{v===null?localStorage.removeItem(KEY):localStorage.setItem(KEY,v)}catch(e){}}
function here(p){var path=location.pathname.split('/').pop()||'index.html';var pp=p.split('?')[0];if(path!==pp)return false;
 var q=p.split('?')[1];if(!q)return true;return location.search.indexOf(q)>=0}
var css=document.createElement('style');css.textContent=
 '.tour-hole{position:fixed;z-index:60;border-radius:14px;box-shadow:0 0 0 9999px rgba(8,6,10,.55);pointer-events:none;transition:all .25s;outline:2px solid var(--accent-fill)}'+
 '.tour-card{position:fixed;z-index:61;right:20px;bottom:20px;width:min(380px,calc(100vw - 40px));background:var(--panel);color:var(--ink);border:1px solid var(--accent-fill);border-radius:16px;padding:16px 18px;box-shadow:0 20px 60px rgba(0,0,0,.5);font:15px/1.5 var(--disp)}'+
 '.tour-card .tm{font:600 11px var(--mono);color:var(--muted);text-transform:uppercase;letter-spacing:.06em}.tour-card h3{margin:4px 0 6px;font-size:19px}.tour-card p{margin:0 0 12px}'+
 '.tour-card .tb{display:flex;gap:8px;align-items:center}.tour-card .tb .x{margin-left:auto;background:none;border:0;color:var(--muted);cursor:pointer;font:inherit;text-decoration:underline}'+
 '.tour-bar{height:4px;background:var(--panel2);border-radius:2px;margin:0 0 10px;overflow:hidden}.tour-bar i{display:block;height:100%;background:var(--accent-fill)}';
document.head.appendChild(css);
// Tour button in every header
var hb=document.getElementById('theme');
if(hb&&!document.getElementById('tourbtn')){var b=document.createElement('button');b.id='tourbtn';b.textContent='Tour';b.style.marginRight='8px';b.onclick=function(){set(0);go(0)};hb.parentNode.insertBefore(b,hb)}
var hole,card,target;
function close(){set(null);if(hole)hole.remove();if(card)card.remove();hole=card=null;window.removeEventListener('scroll',place);window.removeEventListener('resize',place)}
function place(){if(!hole)return;if(!target){hole.style.display='none';return}var r=target.getBoundingClientRect(),pad=8;
 hole.style.display='block';hole.style.left=(r.left-pad)+'px';var hh=(document.querySelector('header')||{}).offsetHeight||60;hole.style.top=(Math.max(hh,r.top-pad))+'px';hole.style.width=(r.width+2*pad)+'px';hole.style.height=(Math.min(r.height+2*pad,innerHeight-Math.max(hh,r.top-pad)-10))+'px'}
function go(i){var st=STEPS[i];if(!st){close();return}set(i);if(!here(st.p)){location.href=BASE+st.p;return}show(i)}
function show(i){var st=STEPS[i];
 if(!hole){hole=document.createElement('div');hole.className='tour-hole';document.body.appendChild(hole);card=document.createElement('div');card.className='tour-card';card.setAttribute('role','dialog');card.setAttribute('aria-live','polite');document.body.appendChild(card);
  window.addEventListener('scroll',place,{passive:true});window.addEventListener('resize',place)}
 target=document.querySelector(st.s);
 if(target){target.scrollIntoView({block:'center',behavior:'smooth'})}
 card.innerHTML='<div class="tour-bar"><i style="width:'+Math.round(100*(i+1)/STEPS.length)+'%"></i></div><div class="tm">Tour · step '+(i+1)+' of '+STEPS.length+'</div><h3>'+st.t+'</h3><p>'+st.b+'</p>'+
  '<div class="tb">'+(i>0?'<button class="btn" id="tprev">Back</button>':'')+'<button class="btn primary" id="tnext">'+(i===STEPS.length-1?'Finish':'Next')+'</button><button class="x" id="tx">Close tour</button></div>';
 document.getElementById('tnext').onclick=function(){i===STEPS.length-1?close():go(i+1)};
 if(document.getElementById('tprev'))document.getElementById('tprev').onclick=function(){go(i-1)};
 document.getElementById('tx').onclick=close;
 setTimeout(place,450);setTimeout(place,1200);
}
document.addEventListener('keydown',function(e){if(!card)return;if(e.key==='Escape')close()});
var q=new URLSearchParams(location.search),SEEN="a2v-tour-seen";
function seen(){try{return localStorage.getItem(SEEN)==='1'}catch(e){return true}}
function markSeen(){try{localStorage.setItem(SEEN,'1')}catch(e){}}
if(q.get('tour')==='1'){set(0)}
// First visit to the overview page: start the tour once. ?tour=0 skips it.
if(get()===null&&here('index.html')&&!seen()&&q.get('tour')!=='0'&&!location.hash){set(0)}
if(get()!==null)markSeen();
var cur=get();
if(cur!==null&&STEPS[cur]){if(here(STEPS[cur].p)){setTimeout(function(){show(cur)},500)}else if(q.get('tour')==='1'){go(cur)}else{
 // tour active but the reader went elsewhere: offer to continue
 setTimeout(function(){show(cur);var n=document.getElementById('tnext');if(n){n.textContent='Continue the tour';n.onclick=function(){go(cur)}}},500)}}
})();
