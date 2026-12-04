const C="namib-v4",ASSETS=["/","/static/css/style.css","/static/js/app.js","/static/js/chatbot.js","/static/js/dashboard.js","/static/images/robot.svg","/static/manifest.json","/api/faq","/api/status"];
self.addEventListener("install",e=>e.waitUntil(caches.open(C).then(c=>c.addAll(ASSETS)).then(()=>self.skipWaiting())));
self.addEventListener("activate",e=>e.waitUntil(clients.claim()));
self.addEventListener("fetch",e=>{if(e.request.method!="GET")return;
e.respondWith(fetch(e.request).then(r=>{const k=r.clone();caches.open(C).then(c=>c.put(e.request,k));return r}).catch(()=>caches.match(e.request)))});
