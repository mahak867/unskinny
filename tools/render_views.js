// Studio renders + README screenshots from the offline page. Usage: NODE_PATH=$(npm root -g) node tools/render_views.js
const {chromium}=require('playwright');const path=require('path');const ROOT=path.resolve(__dirname,'..');
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']});
const p=await b.newPage({viewport:{width:1200,height:900},deviceScaleFactor:2,colorScheme:'dark'});
p.setDefaultTimeout(240000);await p.route('**/fonts.googleapis.com/**',r=>r.abort());
await p.goto('file://'+ROOT+'/unskinny-mk2.html');await p.waitForFunction(()=>window.MK2BAR,null,{timeout:60000});await p.waitForTimeout(5000);
const st=await p.$('#stage'),wait=ms=>p.waitForTimeout(ms),IM=ROOT+'/images/',OUT=ROOT+'/out/';
const cam=(pos,tgt)=>p.evaluate(([a,t])=>{const v=window.MK2VIEW;v.cam.position.set(...a);v.ctl.target.set(...t)},[pos,tgt||[-90,0,-5]]);
const ui=on=>p.evaluate(on=>document.querySelectorAll('#stage .ctrl,#stage .hud,#stage .legend,#status').forEach(e=>e.style.visibility=on?'':'hidden'),on);
await p.evaluate(()=>window.MK2VIEW.freeze(0.55));
// clean studio renders (no UI)
await ui(false);
await cam([250,-400,235]);await wait(1500);await st.screenshot({path:OUT+'render_iso.png'});
await cam([-90,-1,640]);await wait(1500);await st.screenshot({path:OUT+'render_top.png'});
await cam([600,-60,70]);await wait(1500);await st.screenshot({path:OUT+'render_front.png'});
await cam([150,-150,60],[0,0,0]);await wait(1500);await st.screenshot({path:OUT+'render_weapon_closeup.png'});
await cam([-330,-260,150],[-170,0,0]);await wait(1500);await st.screenshot({path:OUT+'render_rear.png'});
// turntable frames for the GIF
for(let i=0;i<24;i++){const a=-1.0+i/24*2*Math.PI;await cam([-90+470*Math.cos(a),470*Math.sin(a),240]);await p.evaluate(i=>window.MK2VIEW.freeze(0.55+i*0.5236),i);await wait(250);
  await st.screenshot({path:OUT+'_frame'+String(i).padStart(2,'0')+'.png'})}
// README screenshots (with UI)
await ui(true);await p.evaluate(()=>window.MK2VIEW.unfreeze());
await p.click('[data-view=iso]');await wait(3000);await st.screenshot({path:IM+'viewer-iso.png'});
await p.click('#xray');await cam([-60,-260,240],[-120,0,0]);await wait(1500);await st.screenshot({path:IM+'viewer-xray.png'});await p.click('#xray');
await p.click('[data-view=iso]');await p.click('#explode');await wait(3500);await st.screenshot({path:IM+'viewer-exploded.png'});await p.click('#explode');await wait(2500);
await p.click('[data-view=iso]');await p.click('#xray');await p.click('#stress');await wait(3000);await st.screenshot({path:IM+'viewer-stress-map.png'});await p.click('#stress');await p.click('#xray');
await p.click('[data-view=top]');await p.click('#sweep');await wait(3000);await st.screenshot({path:IM+'viewer-bar-sweep.png'});await p.click('#sweep');
await p.click('[data-view=side]');await wait(3000);await st.screenshot({path:IM+'viewer-side.png'});
// fight simulator
await p.evaluate(()=>document.getElementById('arena').scrollIntoView({block:'center'}));await p.selectOption('#opp','vert');await p.click('#fight');
for(let i=0;i<300;i++){await wait(150);if(await p.evaluate(()=>document.querySelectorAll('#flog li.me').length>=2))break}
await wait(150);await (await p.$('#arena')).screenshot({path:IM+'fight-arena.png'});
const fs=await p.evaluateHandle(()=>[...document.querySelectorAll('section')].find(s=>s.querySelector('h2')?.textContent==='Fight simulator'));
await fs.asElement().screenshot({path:IM+'fight-simulator.png'});
await b.close();console.log('renders done')})();
