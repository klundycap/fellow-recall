import re,shutil,os,json,sys
from PIL import Image,ImageDraw
here=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(here,"claude-artifact.html")).read()
out=os.path.dirname(here)  # app lives at the repo root
VERSION=sys.argv[1] if len(sys.argv)>1 else "1"
def rep(s,old,new):
    assert s.count(old)==1,(old[:60],s.count(old));return s.replace(old,new)
s=src
s=rep(s,'<meta name="claude:viewport-fit-sides" content="cover">\n','')
head='''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#EEF1F5" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0D1118" media="(prefers-color-scheme: dark)">
<meta name="description" content="Pain medicine flashcards with recall and clinic faces.">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon-192.png">
<link rel="apple-touch-icon" href="icon-180.png">
<meta name="apple-mobile-web-app-capable" content="yes">
'''
s=head+s
s=rep(s,'</style>\n','html{-webkit-text-size-adjust:100%}body{margin:0}:root{padding-top:env(safe-area-inset-top,0px)}img{max-width:100%}\n</style>\n</head>\n<body>\n')
# settings: API key
s=rep(s,'''    <div class="section">
      <h2>Study and Claude</h2>''','''    <div class="section">
      <h2>Claude API key</h2>
      <p class="note">Ask, Distill and the clinic-face writer use your key from console.anthropic.com. It is saved only on this device and sent only to Anthropic.</p>
      <input type="password" id="apiKey" placeholder="sk-ant-…" autocomplete="off" aria-label="Claude API key">
      <div class="row"><button class="primary" type="button" id="keySave">Save key</button><button class="ghost" type="button" id="keyTest">Test key</button></div>
      <p class="status" id="keyStatus"></p>
    </div>

    <div class="section">
      <h2>Study and Claude</h2>''')
s=rep(s,'''const errMsg=''','''ERR.no_key="Add your Claude API key in Deck › Claude API key first.";ERR.bad_key="Your API key was rejected. Check it in Deck › Claude API key.";ERR.offline="No internet connection. Studying works offline, but drafting cards needs a connection.";ERR.invalid_request="Claude couldn't accept that request. Try a shorter text or check your account's credit.";
const errMsg=''')
s=rep(s,'''setSync("ok","Synced");
    }else{''','''setSync("ok",window.FR_STANDALONE?"Saved":"Synced");
    }else{''')
s=s.replace('setSync("ok","Synced")','setSync("ok",window.FR_STANDALONE?"Saved":"Synced")')
s=s.replace('setSync("busy","Syncing")','setSync("busy",window.FR_STANDALONE?"Loading":"Syncing")')
s=rep(s,'''window.addEventListener("pagehide",''','''if(window.FR_KEY){
  const st=$("#keyStatus");const k=window.FR_KEY.get();$("#apiKey").value=k;st.textContent=k?"A key is saved on this device.":"No key saved yet.";
  $("#keySave").onclick=()=>{const v=$("#apiKey").value.trim();window.FR_KEY.set(v);st.className="status";st.textContent=v?"Key saved on this device.":"Key removed.";};
  $("#keyTest").onclick=async e=>{const v=$("#apiKey").value.trim();if(v)window.FR_KEY.set(v);e.target.disabled=true;st.className="status";st.innerHTML='<span class="spinner"></span>Testing';
    try{await window.FR_KEY.test();st.textContent="The key works."}catch(err){st.className="status err";st.textContent=errMsg(err)}finally{e.target.disabled=false}};
}
document.addEventListener("visibilitychange",()=>{if(document.visibilityState==="hidden"&&(dirty.size||metaDirty))flush()});
window.addEventListener("pagehide",''')
s=rep(s,'<script>\n"use strict";','<script src="anthropic-sdk.js?v='+VERSION+'"></script>\n<script src="shim.js?v='+VERSION+'"></script>\n<script>\n"use strict";')
s+='\n</body>\n</html>\n'
open(os.path.join(out,"index.html"),"w").write(s)
# shim.js and anthropic-sdk.js live at the repo root and are edited there
json.dump({"name":"Fellow Recall","short_name":"Recall","description":"Pain medicine flashcards with recall and clinic faces.",
 "start_url":"./","scope":"./","display":"standalone","orientation":"portrait","background_color":"#EEF1F5","theme_color":"#3D47D9",
 "icons":[{"src":"icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png"},
          {"src":"icon-maskable-512.png","sizes":"512x512","type":"image/png","purpose":"maskable"}]},open(os.path.join(out,"manifest.webmanifest"),"w"),indent=1)
open(os.path.join(out,"sw.js"),"w").write('''const CACHE="fellow-recall-v%s";
const SHELL=["./","index.html","shim.js?v=%s","anthropic-sdk.js?v=%s","manifest.webmanifest","icon-192.png","icon-512.png"];
self.addEventListener("install",e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()))});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener("fetch",e=>{
  const u=new URL(e.request.url);
  if(e.request.method!=="GET")return;
  if(u.origin===location.origin){
    // network first for the page so updates arrive; cache for offline
    if(e.request.mode==="navigate"){e.respondWith(fetch(e.request).then(r=>{const c=r.clone();caches.open(CACHE).then(x=>x.put("index.html",c));return r}).catch(()=>caches.match("index.html")));return}
    e.respondWith(caches.match(e.request).then(r=>r||fetch(e.request).then(n=>{const c=n.clone();caches.open(CACHE).then(x=>x.put(e.request,c));return n})));
  }else if(u.hostname==="fonts.googleapis.com"||u.hostname==="fonts.gstatic.com"){
    e.respondWith(caches.match(e.request).then(r=>r||fetch(e.request).then(n=>{const c=n.clone();caches.open(CACHE).then(x=>x.put(e.request,c));return n})));
  }
});
// evening reminder: Android Chrome wakes the installed app now and then (periodic background sync)
function frIdb(){return new Promise((res,rej)=>{const r=indexedDB.open("fellow-recall",1);r.onupgradeneeded=()=>r.result.createObjectStore("docs");r.onsuccess=()=>res(r.result);r.onerror=()=>rej(r.error)})}
function frGet(d,k){return new Promise(res=>{const q=d.transaction("docs").objectStore("docs").get(k);q.onsuccess=()=>res(q.result);q.onerror=()=>res(null)})}
function frPut(d,k,v){return new Promise(res=>{const t=d.transaction("docs","readwrite");t.objectStore("docs").put(v,k);t.oncomplete=res;t.onerror=res})}
function frDay(t){const d=new Date(t);return d.getFullYear()+"-"+(d.getMonth()+1)+"-"+d.getDate()}
async function frRemind(){
  const d=await frIdb();const r=await frGet(d,"__reminder");if(!r||!r.on||!r.count||r.notified===r.day)return;
  const now=new Date(),hm=(r.time||"18:00").split(":").map(Number);let when="";
  if(r.day===frDay(now)&&now.getHours()*60+now.getMinutes()>=hm[0]*60+hm[1])when="today";
  else if(r.day===frDay(now-864e5)&&now.getHours()>=7&&now.getHours()<12)when="yesterday";
  if(!when)return;
  await self.registration.showNotification("Review your new cards",{body:"You added "+r.count+" new card"+(r.count>1?"s":"")+" "+when+". A quick pass now helps them stick.",icon:"icon-192.png",badge:"icon-192.png",tag:"fr-review",data:{url:"./?review=new"}});
  r.notified=r.day;await frPut(d,"__reminder",r);
}
self.addEventListener("periodicsync",e=>{if(e.tag==="fr-review")e.waitUntil(frRemind())});
self.addEventListener("message",e=>{if(e.data&&e.data.fr==="remind-now")e.waitUntil(frRemind())});
self.addEventListener("notificationclick",e=>{e.notification.close();const url=(e.notification.data&&e.notification.data.url)||"./";
  e.waitUntil(self.clients.matchAll({type:"window",includeUncontrolled:true}).then(cs=>{for(const c of cs){if("focus" in c){c.postMessage({fr:"review-new"});return c.focus()}}return self.clients.openWindow(url)}))});
'''%(VERSION,VERSION,VERSION))
# icons: a pixel plant in bloom in a terracotta pot, on deep navy (matches the progress art)
def icon(size,maskable=False):
    G=32;BG=(20,26,36,255)
    px={}
    def rect(x,y,w,h,c):
        for i in range(x,x+w):
            for j in range(y,y+h):px[(i,j)]=c+(255,)
    POT=(226,140,70);RIM=(176,98,44);SOIL=(92,62,40);STEM=(56,160,98);LEAF=(126,212,150);PET=(236,96,96);CORE=(246,206,84)
    rect(8,21,16,2,RIM);rect(9,23,14,2,POT);rect(10,25,12,2,POT);rect(11,27,10,2,POT);rect(12,29,8,1,RIM);rect(9,20,14,1,SOIL)
    rect(15,9,2,11,STEM)
    for y,side in [(17,-1),(14,1),(11,-1)]:
        if side<0:rect(13,y,2,1,LEAF);rect(11,y-1,3,1,LEAF);rect(10,y-2,2,1,LEAF)
        else:rect(17,y,2,1,LEAF);rect(18,y-1,3,1,LEAF);rect(20,y-2,2,1,LEAF)
    rect(13,2,6,2,PET);rect(11,4,2,4,PET);rect(19,4,2,4,PET);rect(13,8,6,2,PET);rect(13,4,6,4,CORE)
    rect(12,3,1,1,PET);rect(19,3,1,1,PET);rect(12,8,1,1,PET);rect(19,8,1,1,PET)
    for (a,b) in [(25,3),(24,4),(25,4),(26,4),(25,5)]:px[(a,b)]=(255,255,255,255)
    px[(6,8)]=CORE+(255,)
    S=size*8;im=Image.new("RGBA",(S,S),BG if maskable else (0,0,0,0));d=ImageDraw.Draw(im)
    if not maskable:d.rounded_rectangle([0,0,S-1,S-1],radius=int(S*.22),fill=BG)
    k=0.70 if maskable else 0.86;cell=S*k/G;off=(S-S*k)/2
    for (x,y),col in px.items():
        x0=off+x*cell;y0=off+(y+1)*cell;d.rectangle([round(x0),round(y0),round(x0+cell)-1,round(y0+cell)-1],fill=col)
    return im.resize((size,size),Image.LANCZOS)
icon(192).save(os.path.join(out,"icon-192.png"));icon(512).save(os.path.join(out,"icon-512.png"))
icon(180,True).convert("RGB").save(os.path.join(out,"icon-180.png"));icon(512,True).save(os.path.join(out,"icon-maskable-512.png"))
print("built",os.listdir(out))
