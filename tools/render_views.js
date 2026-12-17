// Studio renders, turntable GIF frames and README screenshots from a bot's offline page.
// Usage: NODE_PATH=$(npm root -g) node tools/render_views.js [page.html] [images dir] [out dir]
//   default: unskinny-mk3.html images/ out/      heavyweight: h60/unskinny-h60.html h60/images/ h60/out/
const {chromium}=require('playwright');const path=require('path');const fs=require('fs');const ROOT=path.resolve(__dirname,'..');
const PAGE=path.resolve(ROOT,process.argv[2]||'unskinny-mk3.html'),IM=path.resolve(ROOT,process.argv[3]||'images')+'/',OUT=path.resolve(ROOT,process.argv[4]||'out')+'/';
fs.mkdirSync(IM,{recursive:true});fs.mkdirSync(OUT,{recursive:true});
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});
const p=await b.newPage({viewport:{width:1200,height:900},deviceScaleFactor:2,colorScheme:'dark'});
p.setDefaultTimeout(240000);await p.route('**/fonts.googleapis.com/**',r=>r.abort());
await p.goto('file://'+PAGE);await p.waitForFunction(()=>window.BOTBAR,null,{timeout:90000});await p.waitForTimeout(5000);
const st=await p.$('#stage'),wait=ms=>p.waitForTimeout(ms),R=await p.evaluate(()=>window.BOT.view.renders),C=await p.evaluate(()=>window.BOT.view.center);
const cam=(pos,tgt)=>p.evaluate(([a,t])=>{const v=window.BOTVIEW;v.cam.position.set(...a);v.ctl.target.set(...t)},[pos,tgt||C]);
const ui=on=>p.evaluate(on=>document.querySelectorAll('#stage .ctrl,#stage .hud,#stage .legend,#status').forEach(e=>e.style.visibility=on?'':'hidden'),on);
await p.evaluate(()=>window.BOTVIEW.freeze(0.55));
// clean studio renders (no UI)
await ui(false);
for(const k of ['iso','top','front','weapon_closeup','rear']){await cam(...R[k]);await wait(1500);await st.screenshot({path:OUT+'render_'+k+'.png'})}
// turntable frames for the GIF
const T=R.turntable;
for(let i=0;i<24;i++){const a=-1.0+i/24*2*Math.PI;await cam([C[0]+T.r*Math.cos(a),C[1]+T.r*Math.sin(a),T.z]);await p.evaluate(i=>window.BOTVIEW.freeze(0.55+i*0.5236),i);await wait(250);
  await st.screenshot({path:OUT+'_frame'+String(i).padStart(2,'0')+'.png'})}
// README screenshots (with UI)
await ui(true);await p.evaluate(()=>window.BOTVIEW.unfreeze());
await p.click('[data-view=iso]');await wait(3000);await st.screenshot({path:IM+'viewer-iso.png'});
await p.click('#xray');await cam(...R.xray);await wait(1500);await st.screenshot({path:IM+'viewer-xray.png'});await p.click('#xray');
await p.click('[data-view=iso]');await p.click('#explode');await wait(3500);await st.screenshot({path:IM+'viewer-exploded.png'});await p.click('#explode');await wait(2500);
await p.click('[data-view=iso]');await p.click('#xray');await p.click('#stress');await wait(3000);await st.screenshot({path:IM+'viewer-stress-map.png'});await p.click('#stress');await p.click('#xray');
await p.click(R.sweepView?'[data-view='+R.sweepView+']':'[data-view=top]');await p.click('#sweep');await wait(3000);await st.screenshot({path:IM+'viewer-bar-sweep.png'});await p.click('#sweep');
await p.click('[data-view=side]');await wait(3000);await st.screenshot({path:IM+'viewer-side.png'});
// design lab and checks
const sec=t=>p.evaluateHandle(t=>[...document.querySelectorAll('section')].find(s=>s.querySelector('h2')?.textContent===t),t);
await (await sec('Design lab')).asElement().screenshot({path:IM+'design-lab.png'});
await (await sec('Design checks')).asElement().screenshot({path:IM+'design-checks.png'});
// fight simulator
await p.evaluate(()=>document.getElementById('arena').scrollIntoView({block:'center'}));await p.selectOption('#opp',R.fightOpp||'vert');await p.click('#fight');
for(let i=0;i<400;i++){await wait(150);if(await p.evaluate(()=>document.querySelectorAll('#flog li.me').length>=2))break}
await wait(150);await (await p.$('#arena')).screenshot({path:IM+'fight-arena.png'});
await (await sec('Fight simulator')).asElement().screenshot({path:IM+'fight-simulator.png'});
await b.close();console.log('renders done')})();
