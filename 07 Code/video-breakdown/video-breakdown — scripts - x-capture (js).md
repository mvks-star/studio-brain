---
type: code
tags: [code, js]
status: snapshot
updated: 2026-12-06
source: "rstudio-skills/video-breakdown/scripts/x-capture.js"
lines: 71
---
> Код из `rstudio-skills/video-breakdown/scripts/x-capture.js` (2026-12-06, 62ff3a5, 71 строк). Карточка: [[video-breakdown]] · Репозиторий: [[rstudio-skills]]

```javascript
// x-capture.js - capture frames from X (Twitter) posts in the built-in browser pane, no downloads.
// Paste the whole file with javascript_tool on an x.com post page (CSP blocks eval after reloads).
// Then: await __cap.go('/user/status/<id>') to move between posts (SPA, keeps __cap alive).
// Draw with grid / crops / phases / one, then `computer zoom` region [0,0,784,600] at scale 1.
// See SKILL.md "X / Twitter posts without downloading".
window.__cap = (function(){
  const st = {vi:0};
  function art(){ return document.querySelector('article[tabindex="-1"]') || document.querySelector('article'); }
  function vids(){ const a=art(); return a? [...a.querySelectorAll('video')] : [...document.querySelectorAll('video')]; }
  function vid(){ return st.v || vids()[st.vi]; }
  function use(i){ st.vi=i; st.v=null; const v=vid(); return v?{i, dur:v.duration,w:v.videoWidth,h:v.videoHeight}:null; }
  function ensure(){ let c=document.getElementById('__capc');
    if(!c){ c=document.createElement('canvas'); c.id='__capc'; document.body.appendChild(c); }
    c.style.cssText='position:fixed;left:0;top:0;z-index:2147483647;background:#000;display:block;';
    c.width=innerWidth; c.height=innerHeight; c.style.width=innerWidth+'px'; c.style.height=innerHeight+'px'; return c; }
  async function seek(t){ const v=vid(); v.pause(); v.muted=true; t=Math.max(0,Math.min(t,v.duration-0.02));
    if(Math.abs(v.currentTime-t)>0.0005){ await new Promise(r=>{ const to=setTimeout(r,4000); v.addEventListener('seeked',()=>{clearTimeout(to);r();},{once:true}); v.currentTime=t; }); }
    let n=0; while(v.readyState<2 && n<80){ await new Promise(r=>setTimeout(r,50)); n++; } return v.currentTime; }
  function clear(c){ const g=c.getContext('2d'); g.fillStyle='#000'; g.fillRect(0,0,c.width,c.height); return g; }
  // overview sheet: one frame per time, labelled with the second
  async function grid(times, cols, rows, lab){ const v=vid(); const c=ensure(); const g=clear(c); cols=cols||4; rows=rows||Math.ceil(times.length/cols);
    const cw=c.width/cols, ch=c.height/rows; const s=Math.min(cw/v.videoWidth,ch/v.videoHeight);
    for(let i=0;i<times.length;i++){ await seek(times[i]); const x=(i%cols)*cw, y=Math.floor(i/cols)*ch; const w=v.videoWidth*s,h=v.videoHeight*s;
      g.drawImage(v,x+(cw-w)/2,y+(ch-h)/2,w,h); if(lab!==false){ g.font='bold 13px Arial'; g.fillStyle='rgba(0,0,0,.75)'; g.fillRect(x+2,y+2,46,17); g.fillStyle='#ff0'; g.fillText(times[i].toFixed(2),x+5,y+15);} }
    return {cols,rows,n:times.length}; }
  // crops: [{t, r:[fx,fy,fw,fh] (fractions of the video), s:1 = native}] packed left-to-right, max 784 px wide
  async function crops(list, gap){ const v=vid(); const c=ensure(); const g=clear(c); gap=gap??6; let x=0,y=0,rowh=0; const out=[]; const CW=784;
    for(const it of list){ const [fx,fy,fw,fh]=it.r; const sx=fx*v.videoWidth, sy=fy*v.videoHeight, sw=fw*v.videoWidth, sh=fh*v.videoHeight;
      let s=it.s||1; let w=Math.round(sw*s), h=Math.round(sh*s); if(w>CW){ s=CW/sw; w=CW; h=Math.round(sh*s);} if(h>c.height){ s=c.height/sh; h=c.height; w=Math.round(sw*s);}
      if(x+w>CW){ x=0; y+=rowh+gap; rowh=0; }
      if(y+h>c.height){ out.push({t:it.t, skipped:true}); continue; }
      await seek(it.t); g.drawImage(v,sx,sy,sw,sh,x,y,w,h); out.push({t:it.t, rect:[x,y,w,h], s:+s.toFixed(3)}); x+=w+gap; rowh=Math.max(rowh,h); }
    return out; }
  function hide(){ const c=document.getElementById('__capc'); if(c) c.style.display='none'; }
  function spa(path){ history.pushState({},'',path); dispatchEvent(new PopStateEvent('popstate',{state:{}})); return location.pathname; }
  return {st,art,vids,vid,use,seek,grid,crops,hide,spa,ensure,clear};
})();
// phase sheet: n frames of one region every `step` seconds, labelled "+N ms"
__cap.phases = async function(t0, step, n, r, cols, lab){ const v=__cap.vid(); const c=__cap.ensure(); const g=__cap.clear(c); cols=cols||4; const rows=Math.ceil(n/cols);
  const cw=c.width/cols, ch=c.height/rows; const [fx,fy,fw,fh]=r; const sx=fx*v.videoWidth, sy=fy*v.videoHeight, sw=fw*v.videoWidth, sh=fh*v.videoHeight; const s=Math.min(cw/sw,ch/sh);
  for(let i=0;i<n;i++){ const t=t0+i*step; await __cap.seek(t); const x=(i%cols)*cw, y=Math.floor(i/cols)*ch; const w=sw*s,h=sh*s; g.drawImage(v,sx,sy,sw,sh,x+(cw-w)/2,y+(ch-h)/2,w,h);
    if(lab!==false){ g.font='bold 12px Arial'; g.fillStyle='rgba(0,0,0,.8)'; g.fillRect(x+1,y+1,64,15); g.fillStyle='#0f0'; g.fillText('+'+Math.round(i*step*1000)+'ms',x+3,y+13);} }
  return {cols,rows,cell:[cw,ch],s:+s.toFixed(3)}; };
// images of the post
__cap.icrop = function(list, gap){ const im=__cap.st.img; const c=__cap.ensure(); const g=__cap.clear(c); gap=gap??6; let x=0,y=0,rowh=0; const out=[];
  for(const it of list){ const [fx,fy,fw,fh]=it.r||[0,0,1,1]; const sx=fx*im.naturalWidth, sy=fy*im.naturalHeight, sw=fw*im.naturalWidth, sh=fh*im.naturalHeight;
    let s=it.s||1; let w=Math.round(sw*s), h=Math.round(sh*s); if(w>784){ s=784/sw; w=784; h=Math.round(sh*s);} if(h>c.height){ s=c.height/sh; h=c.height; w=Math.round(sw*s);}
    if(x+w>784){ x=0; y+=rowh+gap; rowh=0; } if(y+h>c.height){ out.push({skipped:true}); continue; }
    g.drawImage(im,sx,sy,sw,sh,x,y,w,h); out.push({rect:[x,y,w,h], s:+s.toFixed(3)}); x+=w+gap; rowh=Math.max(rowh,h); }
  return out; };
__cap.info = function(){ const a=__cap.art(); const t=a&&a.querySelector('[data-testid="tweetText"]');
  return {text: t?t.innerText:document.title, imgs: a?[...a.querySelectorAll('img')].map(i=>i.src).filter(s=>s.includes('/media/')):[], vids: __cap.vids().map(v=>[+v.duration.toFixed(2),v.videoWidth,v.videoHeight]), stats: (a&&a.querySelector('[role=group]'))?a.querySelector('[role=group]').getAttribute('aria-label'):null}; };
__cap.go = async function(path){ __cap.hide(); __cap.st.v=null; __cap.st.vi=0; __cap.spa(path); await new Promise(r=>setTimeout(r,4500)); return __cap.info(); };
// frame-difference scan (async; poll with wait())
__cap.scan = function(step, t0, t1){ const st=__cap.st; const v=__cap.vid(); const W=80,H=Math.max(8,Math.round(80*v.videoHeight/v.videoWidth)); const oc=document.createElement('canvas'); oc.width=W; oc.height=H; const og=oc.getContext('2d',{willReadFrequently:true});
  t1=t1??(v.duration-0.03); t0=t0||0; st.scan={step,t0,d:[],done:false};
  (async()=>{ let prev=null; for(let t=t0; t<=t1+1e-6; t+=step){ await __cap.seek(t); og.drawImage(v,0,0,W,H); const px=og.getImageData(0,0,W,H).data; let s=0;
    if(prev){ for(let i=0;i<px.length;i+=4){ s+=Math.abs(px[i]-prev[i])+Math.abs(px[i+1]-prev[i+1])+Math.abs(px[i+2]-prev[i+2]); } s=s/(W*H*3); }
    st.scan.d.push(+s.toFixed(1)); prev=px; } st.scan.done=true; })();
  return 'started'; };
__cap.wait = async function(ms){ const st=__cap.st; const e=performance.now()+(ms||40000); while(!st.scan.done && performance.now()<e) await new Promise(r=>setTimeout(r,250)); return {done:st.scan.done, n:st.scan.d.length}; };
__cap.holds = function(thr, minDur){ const {step,t0,d}=__cap.st.scan; thr=thr??1.5; minDur=minDur??0.3; const out=[]; let a=null;
  for(let i=1;i<=d.length;i++){ const calm = i<d.length && d[i]<thr; if(calm && a===null) a=i-1; if(!calm && a!==null){ const s=t0+a*step, e=t0+(i-1)*step; if(e-s>=minDur) out.push([+s.toFixed(2),+e.toFixed(2)]); a=null; } }
  return out; };
__cap.peaks = function(thr){ const {step,t0,d}=__cap.st.scan; thr=thr??8; const out=[]; for(let i=1;i<d.length-1;i++){ if(d[i]>=thr && d[i]>=d[i-1] && d[i]>=d[i+1]) out.push([+(t0+i*step).toFixed(2), d[i]]); } return out; };
__cap.loadAll = async function(){ const urls=__cap.info().imgs.map(u=>u.replace(/name=[^&]+/,'name=orig')); __cap.st.all=[]; for(const u of urls){ const im=new Image(); await new Promise(r=>{im.onload=r; im.onerror=r; im.src=u;}); __cap.st.all.push(im);} return __cap.st.all.map(i=>[i.naturalWidth,i.naturalHeight]); };
// whole image k fitted to 784 px (s:10 is clamped), or a sub-region r
__cap.one = function(k, r){ __cap.st.img=__cap.st.all[k]; return __cap.icrop([{r:r||[0,0,1,1], s:10}]); };
document.documentElement.style.overflow='hidden'; document.body.style.overflow='hidden';
'__cap ready';
```
