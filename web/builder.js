// Pipeline price builder: pick a tool per stage. Model-stage prices are calibrated from the five sample runs (average spend
// per video, rewrites included); other options are scaled by the same ratio or use published 2026 list prices.
(function(){

var STAGES=[
 {n:"0",name:"Reference analysis",hint:"How you decide what good looks like",opts:[
  {id:"r0",label:"Watch and take notes",price:0,setup:2,human:0,acc:1,lock:1,flag:["r|Fails the brief's own tip: it asks for video <b>analysis</b> and references to <b>replicate</b>. Both words mean numbers."]},
  {id:"r1",label:"yt-dlp + faster-whisper + FFmpeg",price:0,setup:1.5,human:0,acc:4,lock:1},
  {id:"r2",label:"+ replay heatmaps (data-driven picks)",price:0.01,setup:2,human:0,acc:5,lock:2,flag:["g|Strongest differentiator available: references chosen on measured watch behaviour."]},
  {id:"r3",label:"Paid transcription service",price:0.02,setup:0.4,human:0,acc:4,lock:3},
  {id:"r4",label:"vidIQ: demand, transcripts, watch estimates",price:0,setup:1,human:0,acc:4,lock:3,flag:["w|Shot lengths are model estimates, so they are labelled as estimates. YouTube blocks frame-accurate tools on GitHub's machines."]}]},
 {n:"1",name:"Ingest",hint:"Getting the whole article, tabs included",opts:[
  {id:"i0",label:"Copy and paste by hand",price:0,setup:0,human:10,acc:3,lock:1,flag:["r|Fails requirement 1: read <b>any</b> article from its URL."]},
  {id:"i1",label:"requests + Trafilatura",price:0,setup:0.5,human:0,acc:2,lock:1,flag:["r|Returns the page shell. On the cliffhangers article you lose 3 of 4 method steps and 9 of 10 endings, silently."]},
  {id:"i2",label:"Playwright headless browser",price:0,setup:1.5,human:0,acc:5,lock:1},
  {id:"i3",label:"Crawl4AI (self-host)",price:0,setup:1,human:0,acc:5,lock:1},
  {id:"i4",label:"Firecrawl (managed)",price:0.004,setup:0.2,human:0,acc:4,lock:3},
  {id:"i5",label:"Jina Reader prefix",price:0,setup:0.1,human:0,acc:3,lock:2}]},
 {n:"2",name:"Split into numbered blocks",hint:"Numbered, labelled blocks you can cite",opts:[
  {id:"s0",label:"Plain markdown, no IDs",price:0,setup:0.1,human:0,acc:1,lock:1,flag:["r|With no stable block IDs, 'no invented facts' cannot be tested."]},
  {id:"s1",label:"Custom parser, typed blocks",price:0,setup:2,human:0,acc:5,lock:1},
  {id:"s2",label:"Let the model structure it",price:0.03,setup:0.3,human:0,acc:3,lock:2,flag:["w|Block IDs can shift between runs, which breaks every citation."]}]},
 {n:"4",name:"Extract and select",hint:"Which 20% of the article survives",opts:[
  {id:"e0",label:"Model picks, unlogged",price:0.3,setup:0.2,human:0,acc:2,lock:2,flag:["w|A different cut every run, and no reason an editor can overturn."]},
  {id:"e1",label:"Model proposes, rules rank, cuts logged",price:0.37,setup:1.5,human:0,acc:4,lock:1},
  {id:"e2",label:"Human editor selects",price:0,setup:0,human:20,acc:5,lock:1,flag:["w|Best editorial judgment, but 20 minutes a video is what the brief set out to avoid."]}]},
 {n:"6",name:"Screenplay",hint:"VO, on-screen text, visual note, music, SFX, sources",opts:[
  {id:"w0",label:"One big prompt, free prose",price:2.6,setup:0.2,human:0,acc:2,lock:1,flag:["w|Prose cannot be checked, counted, rendered or diffed."]},
  {id:"w1",label:"Opus-class, structured output, fixed template",price:3.9,setup:2,human:0,acc:5,lock:1},
  {id:"w2",label:"Cheaper model, structured output",price:0.78,setup:2,human:0,acc:3,lock:1},
  {id:"w3",label:"Human scriptwriter",price:400,setup:0,human:0,acc:5,lock:1,flag:["r|At $400 a script this is the status quo the brief exists to replace."]}]},
 {n:"7",name:"Verify",hint:"Prove nothing was invented; flag the unsure",opts:[
  {id:"v0",label:"Prompt says 'be accurate'",price:0,setup:0,human:0,acc:1,lock:1,flag:["r|Fails requirement 4. A request to a system that sometimes guesses is not a control."]},
  {id:"v1",label:"Deterministic checks only",price:0,setup:2.5,human:0,acc:3,lock:1,flag:["w|Catches invention, misses meaning drift such as a dropped condition."]},
  {id:"v2",label:"Checks + same-model second read",price:0.27,setup:3,human:0,acc:4,lock:1,flag:["w|Circular: the same model writes and reviews, so it tends to miss its own inventions."]},
  {id:"v3",label:"Checks + different model, fresh context",price:0.34,setup:3.2,human:0,acc:5,lock:1,flag:["g|Independent review at the same cost. The cheapest credibility upgrade in the build."]},
  {id:"v4",label:"Checks + fresh context + local NLI model",price:0.34,setup:4,human:0,acc:5,lock:1,flag:["g|Three different kinds of checker, one of them free and local. Hard to argue with."]}]},
 {n:"8",name:"Storyboard",hint:"Frames, timing, transitions",opts:[
  {id:"b0",label:"Free-form visual notes",price:0.43,setup:0.2,human:0,acc:2,lock:1,flag:["w|Promises shots the renderer cannot make, so the storyboard stops matching the video."]},
  {id:"b1",label:"Closed set of ~11 layouts",price:0.87,setup:2.5,human:0,acc:5,lock:1},
  {id:"b2",label:"Image model draws each panel",price:1.5,setup:1.5,human:0,acc:2,lock:3,flag:["w|Non-deterministic, so two regenerations cannot be compared. It will also invent product screens."]}]},
 {n:"9",name:"Voice",hint:"The spine the whole video is timed to",opts:[
  {id:"t0",label:"Kokoro, self-hosted (open)",price:0.002,setup:1.5,human:0,acc:3,lock:1},
  {id:"t1",label:"ElevenLabs v4 Turbo / Flash",price:0.3,setup:0.3,human:0,acc:5,lock:3},
  {id:"t2",label:"ElevenLabs v4 / Multilingual",price:0.6,setup:0.3,human:0,acc:5,lock:3},
  {id:"t3",label:"Cartesia Sonic",price:0.37,setup:0.3,human:0,acc:4,lock:3},
  {id:"t4",label:"OpenAI / Google / Azure TTS",price:0.12,setup:0.3,human:0,acc:4,lock:2},
  {id:"t5",label:"Pocket FM's own voice stack",price:0.01,setup:0.5,human:0,acc:5,lock:1,flag:["g|The production answer inside Pocket FM: its own voices, at near-zero cost. Not available to this build."]},
  {id:"t6",label:"Human voice artist",price:150,setup:0,human:0,acc:5,lock:1,flag:["r|Does not survive 55 videos times languages times every re-render."]}]},
 {n:"10",name:"Picture render",hint:"Frames into a watchable file",opts:[
  {id:"p0",label:"HyperFrames (HTML, Apache 2.0)",price:0.01,setup:3,human:0,acc:5,lock:1},
  {id:"p1",label:"Remotion (React, licensed)",price:1.7,setup:3,human:0,acc:5,lock:3,flag:["w|Free only up to 3 people. Above that a company licence from about $100 a month, so the choice sits with procurement."]},
  {id:"p2",label:"Revideo (TypeScript, MIT)",price:0.01,setup:3.5,human:0,acc:4,lock:1},
  {id:"p3",label:"Motion Canvas (MIT, canvas)",price:0.01,setup:4,human:0,acc:4,lock:1,flag:["w|Draws to a canvas, so HTML and CSS layouts are unavailable. That hurts when your visual language is typography."]},
  {id:"p4",label:"Shotstack / Creatomate (managed)",price:0.5,setup:1,human:0,acc:4,lock:4,flag:["w|No server to run, but a fee per render and their format owns your storyboard."]},
  {id:"p5",label:"FFmpeg text drawing only",price:0,setup:1.5,human:0,acc:2,lock:1},
  {id:"p6",label:"Generative video (Sora / Veo class)",price:2.4,setup:0.5,human:0,acc:1,lock:4,flag:["r|Measured: the best model in a 2025 on-screen-text benchmark averaged 0.37. These videos rely on exact text, so this is the one thing it cannot do."]},
  {id:"p7",label:"Avatar presenter (HeyGen / Synthesia)",price:0.8,setup:0.5,human:0,acc:3,lock:4,flag:["w|A synthetic human teaching writers, to an audience already uneasy about AI. Also commits you to that face in every language."]}]},
 {n:"10",name:"Music and sound, mixed in step 10",hint:"Mostly a licensing decision",opts:[
  {id:"m0",label:"Epidemic Sound API (direct licence)",price:0.2,setup:0.5,human:0,acc:5,lock:3},
  {id:"m1",label:"Artlist API",price:0.2,setup:0.5,human:0,acc:4,lock:3},
  {id:"m2",label:"Free library, mixed terms",price:0,setup:0.3,human:0,acc:2,lock:1,flag:["w|Licence varies by track. Fine for a demo, risky on a company channel at 55 videos."]},
  {id:"m3",label:"Other AI music generators",price:0.05,setup:0.5,human:0,acc:2,lock:3,flag:["w|Licence terms vary by service and by plan. Check them before a company channel uses the track."]},
  {id:"m4",label:"No music",price:0,setup:0,human:0,acc:3,lock:1},
  {id:"m5",label:"Eleven Music (AI, licensed)",price:2,setup:0.5,human:0,acc:4,lock:3}]},
 {n:"11",name:"Captions and master",hint:"For sound-off viewers and second-language listeners",opts:[
  {id:"c0",label:"No captions",price:0,setup:0,human:0,acc:1,lock:1,flag:["r|Loses viewers with the sound off, and fails basic accessibility."]},
  {id:"c1",label:"Subtitles built from the script",price:0,setup:0.5,human:0,acc:3,lock:1,flag:["w|Will not catch the places the voice said something else."]},
  {id:"c2",label:"Transcribe the render, burn in, ship SRT",price:0,setup:1.5,human:0,acc:5,lock:1,flag:["g|Captions and an automatic check on the voice, from one step."]}]},
 {n:"12",name:"Gates and publish",hint:"Gates, critic, hold, and a person at the cheap points",opts:[
  {id:"q0",label:"Publish with no gates",price:0,setup:0,human:0,acc:1,lock:1,flag:["r|One wrong line about contract terms costs more than every video saved."]},
  {id:"q1",label:"Hard gates + hold on failure",price:0.0,setup:2,human:0,acc:4,lock:1},
  {id:"q2",label:"Hard gates + visual critic + self-healing + hold, edit distance tracked",price:1.5,setup:3,human:0,acc:5,lock:1,flag:["g|Machines enforce quality between gates; a person approves before production. Pocket FM welcomed review at critical stages."]},
  {id:"q3",label:"Human review queue",price:0,setup:0,human:15,acc:5,lock:1,flag:["w|Reviewing every line by hand is where scale breaks. Approve at gates instead."]}]}
];
var PRESETS={
 ran:["r4","i2","s1","e1","w1","v4","b1","t1","p0","m4","c1","q1"],
 mine:["r2","i2","s1","e1","w1","v4","b1","t1","p0","m5","c2","q2"],
 cheap:["r1","i5","s1","e1","w2","v1","b1","t0","p0","m4","c2","q1"],
 quality:["r2","i2","s1","e1","w1","v4","b1","t1","p0","m5","c2","q2"],
 fast:["r3","i4","s2","e0","w1","v1","b0","t1","p4","m2","c1","q1"],
 fund:["r2","i2","s1","e1","w1","v3","b1","t5","p0","m0","c2","q2"]
};
// What choosing each option means, and what the build chose and why. Shown under each stage.
var IMP={
 r0:"Free, but the numbers are impressions, so no rule in the brief could cite a source.",
 r1:"Exact pace, shots and loudness, free. Needs a machine YouTube does not block.",
 r2:"Adds the moments viewers replay, so picks rest on watch behaviour. Same YouTube block.",
 r3:"Accurate transcripts with no download work, for a small fee. Words only, no shots.",
 r4:"Demand, transcripts and visual estimates with no download. Shot counts are estimates, labelled as such.",
 i0:"Exact, but a person copies every article, and the agent cannot take any URL.",
 i1:"Free and fast, but it reads the page before the content loads and misses most of it.",
 i2:"Reads the page as a browser does, tabs included. About 10 seconds an article.",
 i3:"A similar result to a browser, self-hosted. One more tool to maintain.",
 i4:"No browser to run, for a small fee. The article passes through a third party.",
 i5:"One line of setup and free. Quality depends on their service, and it may miss tabs.",
 s0:"Simplest, but there is nothing to cite, so a made-up fact cannot be caught.",
 s1:"Stable numbered blocks, so every line can be traced to the article.",
 s2:"Less code, but block numbers can change between runs and break every citation.",
 e0:"The cheapest model option, but a different cut each run and no record of why.",
 e1:"A model lists the candidates, rules rank them, and each cut has a logged reason.",
 e2:"The best judgement, but 20 minutes of an editor's time a video.",
 w0:"Cheaper and quick to set up, but the output cannot be checked or rendered by code.",
 w1:"The best writing, checked line by line. The most expensive stage: 68.9% of spend.",
 w2:"About a fifth of the cost. Weaker writing, so more rewrites and more holds (estimate).",
 w3:"Strong writing at about $400 a script, with no automatic checks.",
 v0:"Costs nothing and checks nothing.",
 v1:"Catches invented numbers and names. Misses a changed meaning, such as a dropped condition.",
 v2:"Adds a second read, but the same model tends to miss its own errors.",
 v3:"Adds a reviewer from another company, with fresh context.",
 v4:"Adds a free local fact-checker on top of the outside reviewer.",
 b0:"The most freedom, but it describes shots the renderer cannot make.",
 b1:"Every frame is a layout the renderer can make, so the storyboard and video match.",
 b2:"Rich pictures, but different each time, and it may invent product screens.",
 t0:"Free and private. Less natural, and you run the model yourself.",
 t1:"Professional quality at low cost. Tied to one vendor.",
 t2:"The best quality and more languages, at twice the price.",
 t3:"Fast and good. A smaller range of voices.",
 t4:"The cheapest paid option. Plainer voices.",
 t5:"Pocket FM's own voices at almost no cost. Not available outside Pocket FM.",
 t6:"The best performance, about $150 a video, and every script change needs a new session.",
 p0:"Free, with HTML and CSS layouts. The same input gives the same video.",
 p1:"The same idea in React. Free only for small teams, then a licence.",
 p2:"Free. A smaller community.",
 p3:"Free. Draws to a canvas, so text layout is harder.",
 p4:"No server to run. A fee per render, and their format holds your storyboard.",
 p5:"Free and simple. Plain text slides only.",
 p6:"Striking motion, but on-screen text is unreliable, and these videos depend on exact text.",
 p7:"A presenter on screen. A synthetic face, which this audience may distrust.",
 m0:"Clear rights for company use, for a small fee.",
 m1:"Clear rights, from a different catalogue.",
 m2:"Free. Licence terms vary by track.",
 m3:"Cheap and endless. Licence terms vary by service and plan.",
 m4:"No cost and no rights risk. The video feels flatter.",
 m5:"Music written to each video's mood. Paid plans allow commercial use. About $2 a video (estimate).",
 c0:"Nothing to build. Viewers with the sound off get nothing.",
 c1:"Free and always in step with the script. Misses places where the voice said something else.",
 c2:"Captions plus an automatic check that the voice said the script.",
 q0:"Fastest. Nothing stops a wrong line.",
 q1:"A wrong line stops the run with a reason. Nothing judges the pictures.",
 q2:"Adds a critic for the pictures and tracks how much the checks changed the script.",
 q3:"A person checks every line, about 15 minutes a video."
};
// pick: the build's choice. ran: what the samples used, where different. why: the reason.
var WHY=[
 {pick:"r4",why:"vidIQ gave demand, transcripts and watch estimates for any public video. The code route needs YouTube, which blocks GitHub's machines."},
 {pick:"i2",why:"The articles load their text with JavaScript, tabs included. Only a real browser reads every tab, and a check counts tabs against panels."},
 {pick:"s1",why:"Every scene cites block numbers. The numbers must be the same on every run, so code assigns them."},
 {pick:"e1",why:"A model finds claims and steps well. Rules decide what survives, and each cut is logged so an editor can overturn it."},
 {pick:"w1",why:"The script carries most of the quality. A fixed template lets code check, time and render every line."},
 {pick:"v4",why:"Three kinds of checker catch different errors. On the samples, a second Anthropic model stood in for the outside reviewer, because both outside accounts were out of credit."},
 {pick:"b1",why:"The renderer can draw each of the 11 layouts exactly, so the storyboard always matches the video."},
 {pick:"t1",why:"Pocket FM asked for any professional-sounding voice. Kokoro is the free fallback, used on two samples when the credit ran out."},
 {pick:"p0",why:"Free and open source, and its frames are HTML and CSS, which suits a design built on text."},
 {pick:"m5",ran:"m4",why:"Pocket FM said to pick any relevant music. Eleven Music was chosen, whose paid plans allow commercial use, and a licensed library as the fallback. It is not connected yet, so the samples use a simple generated bed."},
 {pick:"c2",ran:"c1",why:"Captions from a transcript also check the voice. The speech-to-text check hit a library error on the samples, so their captions came from the script."},
 {pick:"q2",ran:"q1",why:"Machines check every line between approvals, and a person approves at the costly points. The picture critic needs images, which did not run, so the samples used hard gates and holds."}
];
var sel={};
function esc(s){return s}
if(!document.getElementById('slots')) return;
function render(){
  var sl=document.getElementById('slots'); sl.innerHTML='';
  var OPEN=window.__builderOpen||(window.__builderOpen={});
  STAGES.forEach(function(st,si){
    var d=document.createElement('div'); d.className='slot'; d.dataset.si=si;
    // Folded by default: the header shows the chosen option; "Change" opens the options and the reason.
    var W=WHY[si]||{}, picked=st.opts.filter(function(x){return x.id===sel[si]})[0]||{label:'none',price:0}, isOpen=!!OPEN[si];
    var h='<div class="sh"><span class="sn">'+st.n+'</span><span class="st">'+st.name+'</span><span class="sw">'+picked.label+' &middot; $'+picked.price.toFixed(picked.price<1?3:2)+(W.pick===picked.id?' &middot; this build':'')+'</span>'+
          '<button class="btn sx" type="button" data-si="'+si+'" aria-expanded="'+isOpen+'">'+(isOpen?'Close':'Change')+'</button></div><div class="opts"'+(isOpen?'':' hidden')+'>';
    st.opts.forEach(function(o){
      var on=sel[si]===o.id?' on':'';
      h+='<button class="opt'+on+'" draggable="true" data-si="'+si+'" data-oid="'+o.id+'" type="button" title="'+(IMP[o.id]||'').replace(/"/g,'&quot;')+'">'+o.label+(W.pick===o.id?' <em class="ours">this build</em>':'')+'<span class="px">$'+o.price.toFixed(o.price<1?3:2)+' &middot; '+o.setup+'h setup'+(o.human?' &middot; '+o.human+'min':'')+'</span></button>';
    });
    h+='</div>';
    var cur=st.opts.filter(function(x){return x.id===sel[si]})[0], ours=st.opts.filter(function(x){return x.id===W.pick})[0], ran=st.opts.filter(function(x){return x.id===W.ran})[0];
    // One line when the reader's pick is this build's choice; two when it differs.
    h+='<div class="why"'+(isOpen?'':' hidden')+'>'+(cur&&cur!==ours?'<p><b>'+cur.label+':</b> '+(IMP[cur.id]||'')+'</p>':'')+
       (ours?'<p class="'+(cur===ours?'':'muted')+'"><b>'+(cur===ours?'This build\'s choice':'This build chose '+ours.label)+'.</b> '+W.why+(ran&&ran!==ours?' The samples ran with: '+ran.label+'.':'')+'</p>':'')+'</div>';
    d.innerHTML=h; sl.appendChild(d);
  });
  sl.querySelectorAll('.sx').forEach(function(b){ b.addEventListener('click',function(){ var k=+b.dataset.si; window.__builderOpen[k]=!window.__builderOpen[k]; render(); }); });
  sl.querySelectorAll('.opt').forEach(function(b){
    b.addEventListener('click',function(){ sel[+b.dataset.si]=b.dataset.oid; render(); });
    b.addEventListener('dragstart',function(ev){ ev.dataTransfer.setData('text/plain',b.dataset.si+':'+b.dataset.oid); });
  });
  sl.querySelectorAll('.slot').forEach(function(s){
    s.addEventListener('dragover',function(ev){ ev.preventDefault(); s.classList.add('over'); });
    s.addEventListener('dragleave',function(){ s.classList.remove('over'); });
    s.addEventListener('drop',function(ev){
      ev.preventDefault(); s.classList.remove('over');
      var p=(ev.dataTransfer.getData('text/plain')||'').split(':');
      if(p.length===2 && +p[0]===+s.dataset.si){ sel[+p[0]]=p[1]; render(); }
    });
  });
  readout();
}
var MEAS=0;fetch('cost_summary.json').then(function(r){return r.json()}).then(function(c){MEAS=c.premium_per_video||0;if(document.getElementById('read').innerHTML)readout()}).catch(function(){});
function readout(){
  var price=0,setup=0,human=0,acc=6,lock=0,flags=[],picked=0;
  STAGES.forEach(function(st,si){
    var o=st.opts.filter(function(x){return x.id===sel[si]})[0];
    if(!o) return; picked++;
    price+=o.price; setup+=o.setup; human+=o.human;
    if(o.acc<acc) acc=o.acc; if(o.lock>lock) lock=o.lock;
    (o.flag||[]).forEach(function(f){ flags.push({k:f.split('|')[0],t:st.n+' '+st.name+': '+f.split('|')[1]}); });
  });
  if(!picked) acc=0;
  var n=55;
  var APPROVE=10; // estimate: read the script and storyboard, then watch the cut. Not yet timed.
  var tot=price*n, hrs=(human+APPROVE)*n/60;
  function meter(label,v,max,txt){
    return '<div class="meter"><span class="mn">'+label+'</span><span class="mt"><i style="width:'+Math.round(100*v/max)+'%"></i></span><span class="mv">'+txt+'</span></div>';
  }
  var html='<div class="big">'+
   '<div><b>$'+(price<10?price.toFixed(2):price.toFixed(0))+'</b><span>per video (calibrated estimate)</span></div>'+
   '<div><b>$'+(tot<1000?tot.toFixed(0):(tot/1000).toFixed(1)+'k')+'</b><span>for 55 videos</span></div>'+
   '<div><b>'+setup.toFixed(1)+'h</b><span>one-off setup</span></div>'+
   '<div><b>'+hrs.toFixed(0)+'h</b><span>human time, 55 videos (estimate)</span></div>'+
   '</div>'+
   (MEAS?'<p style="font-size:13px;margin:0 0 10px">Measured on the five runs: <b>$'+MEAS.toFixed(2)+' a video</b>, every retry included. &quot;As the samples ran&quot; lands within 3% of it; the gap is two videos using the free voice. Other presets add steps that did not run on the samples, such as the visual critic and licensed music, at list prices. Image generation is not in this panel; at $0.15 an image it would add about $2.50 a video.</p>':'')+
   meter('weakest link',acc,5,acc+'/5')+
   meter('lock-in',lock,5,lock+'/5')+
   meter('human per video',Math.min(human+APPROVE,45),45,(human+APPROVE)+'m')+
   '<p style="font-size:12.5px;color:var(--muted);margin:6px 0 0">Human time includes about '+APPROVE+' minutes of approvals a video: reading the script and storyboard, then watching the cut. That is an estimate; approvals are not timed yet.</p>'+
   '<p style="font-size:12.5px;color:var(--muted);margin:10px 0 0">Stages chosen: '+picked+' of 12. Weakest link is the minimum across stages, because truthfulness does not average.</p>';
  if(flags.length){
    html+='<div class="flags">';
    ['r','w','g'].forEach(function(k){
      flags.filter(function(f){return f.k===k}).forEach(function(f){ html+='<div class="'+k+'">'+f.t+'</div>'; });
    });
    html+='</div>';
  } else if(picked===12){
    html+='<div class="flags"><div class="g">No flags. Every stage clears what the brief asked for.</div></div>';
  }
  document.getElementById('read').innerHTML=html;
}
document.querySelectorAll('[data-preset]').forEach(function(b){
  b.addEventListener('click',function(){
    var p=PRESETS[b.dataset.preset]; sel={};
    p.forEach(function(id,i){ sel[i]=id; }); render();
  });
});
(function(){ var p=PRESETS.ran; p.forEach(function(id,i){ sel[i]=id; }); render(); })();

})();
