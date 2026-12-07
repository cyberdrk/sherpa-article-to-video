// One navigation for every page: the top bar links (with the current page accented), a PDF button,
// and a left pane with the page tree, this page's sections and quick links. Works from any folder depth.
(function(){
var me=document.currentScript&&document.currentScript.src||'';
var BASE=me?me.replace(/nav\.js(\?.*)?$/,''):'';
var file=(location.pathname.split('/').pop()||'index.html');
var RUNS=[["s02_gold","Gold contract"],["s01_cliffhangers","Cliffhangers"],["s03_sherpa5","Sherpa in five minutes"],["s04_villains","Villains and rivals"],["s05_listeners","How listeners find you"]];
var TOP=[["The note","note.html"],["Samples","index.html#samples"],["How it works","how.html"],["References","references.html"],["Report cards","report.html"],["Cost","index.html#cost-sec"],["Run it","index.html#run"],["Docs","docs/index.html"]];
var TREE=[
 {t:"Overview",h:"index.html",f:"index.html"},
 {t:"The note",h:"note.html",f:"note.html"},
 {t:"How it works",h:"how.html",f:"how.html"},
 {t:"Reference videos",h:"references.html",f:"references.html"},
 {t:"Report cards",h:"report.html",f:"report.html",kids:RUNS.map(function(r){return [r[1],"report.html#"+r[0]]})},
 {t:"Watch a run",h:"track.html?run=s02_gold",f:"track.html",kids:RUNS.map(function(r){return [r[1],"track.html?run="+r[0]]})},
 {t:"Docs, for developers",h:"docs/index.html",f:"docs/index.html"}
];
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function slug(s){return s.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'').slice(0,48)||'section'}

// favicon: the Pocket FM pink square
if(!document.querySelector('link[rel=icon]')){var ic=document.createElement('link');ic.rel='icon';ic.href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%23E51A4D'/%3E%3Cpath d='M12 9l12 7-12 7z' fill='white'/%3E%3C/svg%3E";document.head.appendChild(ic)}
// top bar
var nav=document.querySelector('header nav');
if(nav){nav.innerHTML=TOP.map(function(x){return '<a href="'+BASE+x[1]+'" data-f="'+x[1].split('#')[0]+'" data-h="'+(x[1].split('#')[1]||'')+'">'+x[0]+'</a>'}).join('');
 Array.prototype.forEach.call(nav.children,function(a){if(!a.dataset.h&&a.dataset.f===file)a.setAttribute('aria-current','page')})}
var hdr=document.querySelector('header'),theme=document.getElementById('theme');
if(hdr&&theme&&!document.querySelector('header .pdfbtn')){var p=document.createElement('a');p.className='pdfbtn';p.href=BASE+'note.pdf';p.setAttribute('download','');p.innerHTML='&#8595; PDF';p.title='Download the full note as a PDF';theme.parentNode.insertBefore(p,theme)}
// Move "Sherpa Academy · Pocket FM" to the right of the header, beside the PDF button.
var org=document.querySelector('header .logo em');if(org&&theme){org.classList.add('org');var pb=document.querySelector('header .pdfbtn');theme.parentNode.insertBefore(org,pb||theme)}
if(hdr&&!document.getElementById('menubtn')){var mb=document.createElement('button');mb.id='menubtn';mb.type='button';mb.textContent='Contents';mb.setAttribute('aria-controls','side');mb.onclick=function(){document.body.classList.toggle('side-open')};hdr.insertBefore(mb,hdr.firstChild)}
function setHdr(){if(hdr)document.documentElement.style.setProperty('--hdr',hdr.offsetHeight+'px')}
setHdr();window.addEventListener('resize',setHdr);

// sections of this page
var main=document.querySelector('main');
var heads=main?Array.prototype.filter.call(main.querySelectorAll('h2, .nsec h3'),function(h){return !h.closest('.guide,.detail,.spanel,.tour-card,#panel,.card.chart')}):[];
var secs=heads.map(function(h){
 var host=h.closest('section[id]'),el=h,id;
 if(h.tagName==='H2'&&host&&host.querySelector('h2')===h){el=host;id=host.id}
 else{id=h.id||slug(h.textContent);var n=id,i=2;while(!h.id&&document.getElementById(n))n=id+'-'+(i++);if(!h.id)h.id=n;id=h.id}
 return {el:el,id:id,t:h.dataset.nav||h.textContent.trim(),sub:h.tagName==='H3'}});

// left pane
var side=document.createElement('aside');side.className='side';side.id='side';side.setAttribute('aria-label','Site navigation');
var here=TREE.filter(function(n){return n.f===file})[0];
var secHtml=secs.length?'<div class="secs">'+secs.map(function(s){return '<div class="'+(s.sub?'sub':'')+'"><a href="#'+esc(s.id)+'" data-s="'+esc(s.id)+'">'+esc(s.t.length>46?s.t.slice(0,44)+'…':s.t)+'</a></div>'}).join('')+'</div>':'';
var html='<div class="kick">Article to Video</div>';
if(!here&&secs.length)html+='<div class="pg on"><a href="#">'+esc(document.title.split('·')[0].trim())+'</a>'+secHtml+'</div>';
html+=TREE.map(function(n){var on=n===here;var kids='';
 if(on&&n.kids){var q=location.search+location.hash;kids='<div class="secs">'+n.kids.map(function(k){var cur=(q.indexOf(k[1].split(/[?#]/)[1])>=0);return '<div><a href="'+BASE+k[1]+'"'+(cur?' class="on"':'')+'>'+esc(k[0])+'</a></div>'}).join('')+'</div>'}
 return '<div class="pg'+(on?' on':'')+'"><a href="'+BASE+n.h+'">'+esc(n.t)+'</a>'+(on?(n.kids?kids:secHtml):'')+'</div>'}).join('');
html+='<div class="kick">Quick links</div><div class="quick"><a href="'+BASE+'note.pdf" download><b>&#8595;</b>Download the PDF</a><a href="'+BASE+'index.html?tour=1"><b>&#9654;</b>Take the 2-minute tour</a><a href="https://github.com/'+((window.A2V&&A2V.REPO)||'cyberdrk/sherpa-article-to-video')+'" target="_blank" rel="noopener"><b>&lt;/&gt;</b>Code on GitHub</a></div>';
side.innerHTML=html;document.body.appendChild(side);document.body.classList.add('has-side');
side.addEventListener('click',function(e){if(e.target.closest('a'))document.body.classList.remove('side-open')});
window.addEventListener('hashchange',function(){if(here&&here.kids)Array.prototype.forEach.call(side.querySelectorAll('.pg.on .secs a'),function(a){a.classList.toggle('on',a.getAttribute('href').split('#')[1]===location.hash.slice(1))})});

// scrollspy: highlight the section in view in the pane, and Samples / Run it / Cost in the top bar on the overview page
var links=side.querySelectorAll('a[data-s]');
function spy(){var y=(parseInt(getComputedStyle(document.documentElement).getPropertyValue('--hdr'))||62)+40,cur=null;
 secs.forEach(function(s){var r=s.el.getBoundingClientRect();if(r.top<=y)cur=s.id});
 if(innerHeight+scrollY>=document.documentElement.scrollHeight-4&&secs.length)cur=secs[secs.length-1].id;
 if(!cur&&secs.length&&file!=='index.html')cur=secs[0].id;
 Array.prototype.forEach.call(links,function(a){a.classList.toggle('on',a.dataset.s===cur)});
 if(nav&&file==='index.html')Array.prototype.forEach.call(nav.children,function(a){if(a.dataset.h){a.dataset.h===cur?a.setAttribute('aria-current','location'):a.removeAttribute('aria-current')}});
}
if(secs.length){window.addEventListener('scroll',spy,{passive:true});setTimeout(spy,300)}
})();
