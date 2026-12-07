const CACHE="fellow-recall-v26";
const SHELL=["./","index.html","shim.js?v=26","anthropic-sdk.js?v=26","manifest.webmanifest","icon-192.png","icon-512.png"];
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
