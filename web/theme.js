(function(){var r=document.documentElement,b=document.getElementById('theme');
function cur(){return r.getAttribute('data-theme')||(matchMedia('(prefers-color-scheme: light)').matches?'light':'dark')}
try{var s=localStorage.getItem('a2v-theme');if(s)r.setAttribute('data-theme',s)}catch(e){}
if(b){b.textContent=cur()==='dark'?'Light':'Dark';b.onclick=function(){var n=cur()==='dark'?'light':'dark';r.setAttribute('data-theme',n);try{localStorage.setItem('a2v-theme',n)}catch(e){}b.textContent=n==='dark'?'Light':'Dark'}}})();
