(function(){var r=document.documentElement,b=document.getElementById('theme');
function sys(){return matchMedia('(prefers-color-scheme: light)').matches?'light':'dark'}
var s=null;try{s=localStorage.getItem('a2v-theme')}catch(e){}
r.setAttribute('data-theme',s||sys());
function cur(){return r.getAttribute('data-theme')}
if(b){b.textContent=cur()==='dark'?'Light':'Dark';b.setAttribute('aria-label','Switch to '+(cur()==='dark'?'light':'dark')+' theme');
 b.onclick=function(){var n=cur()==='dark'?'light':'dark';r.setAttribute('data-theme',n);try{localStorage.setItem('a2v-theme',n)}catch(e){}b.textContent=n==='dark'?'Light':'Dark';b.setAttribute('aria-label','Switch to '+(n==='dark'?'light':'dark')+' theme')}}})();
