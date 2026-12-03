// Cost slider. Defaults come from cost_summary.json (measured from sample runs where available).
(function(){
var el=document.getElementById('cost'); if(!el) return;
fetch('cost_summary.json').then(function(r){return r.json()}).catch(function(){return {}}).then(function(cs){
 var P={premium:cs.premium_per_video||45,lean:cs.lean_per_video||1.5,perLang:cs.per_language||8,perVertical:cs.per_vertical||1.2,rerender:cs.rerender_changed_scene||0.6};
 var S=[["n","Videos (54 cover the academy)",5,600,1,54],["lang","Languages",1,6,1,1],["vert","Vertical cutdowns per video",0,6,1,0],["hand","Hand-made cost per video ($)",100,5000,50,1500]];
 var V={stack:"premium"},h='<div style="display:flex;gap:8px;margin-bottom:12px"><button data-s="premium" class="btn primary">Premium</button><button data-s="lean" class="btn">Lean</button></div>';
 S.forEach(function(s){V[s[0]]=s[5];h+='<label style="display:block;margin:0 0 10px">'+s[1]+' <b id="o_'+s[0]+'" style="float:right" class="mono"></b><input type="range" style="width:100%" min="'+s[2]+'" max="'+s[3]+'" step="'+s[4]+'" value="'+s[5]+'" data-k="'+s[0]+'"></label>'});
 h+='<div id="cost_out" class="grid" style="grid-template-columns:repeat(auto-fill,minmax(160px,1fr));margin-top:10px"></div><p class="muted" id="cost_note" style="font-size:13px"></p>';
 el.innerHTML=h;
 function m(x){return x<10?'$'+x.toFixed(2):x<1e4?'$'+Math.round(x).toLocaleString():'$'+(x/1000).toFixed(1)+'k'}
 function calc(){S.forEach(function(s){document.getElementById('o_'+s[0]).textContent=s[0]==='hand'?'$'+V[s[0]]:V[s[0]]});
  var base=V.stack==='premium'?P.premium:P.lean, per=base+(V.lang-1)*(V.stack==='premium'?P.perLang:0.3)+V.vert*V.lang*P.perVertical, tot=per*V.n, hand=V.hand*V.n*V.lang*(1+0.25*V.vert);
  var tiles=[[m(per),'per article, all versions'],[m(tot),'for '+V.n+' articles'],[m(hand),'hand-made equivalent'],[(tot>0?Math.round(hand/tot):0)+'x','cheaper than hand-made'],[m(P.rerender),'to re-render one changed scene']];
  document.getElementById('cost_out').innerHTML=tiles.map(function(t){return '<div class="card"><div style="font-size:24px;font-weight:700">'+t[0]+'</div><div class="muted" style="font-size:12px">'+t[1]+'</div></div>'}).join('');
  document.getElementById('cost_note').textContent=(cs.measured?'Per-video cost measured from the sample runs ('+cs.measured+'). ':'Estimates from published prices; replaced by measured costs once runs exist. ')+'The hand-made figure is an assumption you can move.';}
 el.addEventListener('input',function(e){var k=e.target.dataset.k;if(k){V[k]=+e.target.value;calc()}});
 el.querySelectorAll('[data-s]').forEach(function(b){b.onclick=function(){V.stack=b.dataset.s;el.querySelectorAll('[data-s]').forEach(function(x){x.className='btn'+(x===b?' primary':'')});calc()}});
 calc();});})();
