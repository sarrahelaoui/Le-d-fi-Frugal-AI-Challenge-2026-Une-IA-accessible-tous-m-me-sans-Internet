const UI={en:{sub:"explorer assistant",hello:"Hello explorer! Ask me about weather, water, battery, equipment or emergencies.",faq:"Frequently asked questions",ph:"Type a message…",on:"Online",off:"Offline",q:["Is it too hot to go outside?","How much water do I have left?","Is my departure checklist complete?","Has a snake been detected?","What is the battery level?","How can I contact the base?","Is my radio working?","I need emergency assistance."]},
fr:{sub:"assistant explorateur",hello:"Bonjour explorateur ! Interrogez-moi sur la météo, l’eau, la batterie, le matériel ou les urgences.",faq:"Questions fréquentes",ph:"Écrivez un message…",on:"En ligne",off:"Hors ligne",q:["Fait-il trop chaud pour sortir ?","Combien d’eau me reste-t-il ?","Ma check-list de départ est-elle complète ?","Un serpent a-t-il été détecté ?","Quel est le niveau de batterie ?","Comment contacter la base ?","Ma radio fonctionne-t-elle ?","J’ai besoin d’aide en urgence."]},
ar:{sub:"مساعد المستكشف",hello:"مرحباً أيها المستكشف! اسألني عن الطقس والماء والبطارية والمعدات والطوارئ.",faq:"الأسئلة الشائعة",ph:"اكتب رسالة…",on:"متصل",off:"غير متصل",q:["هل الحر شديد للخروج؟","كم بقي لدي من الماء؟","هل قائمة الانطلاق مكتملة؟","هل رُصد ثعبان؟","ما مستوى البطارية؟","كيف أتصل بالقاعدة؟","هل الراديو يعمل؟","أحتاج مساعدة طارئة."]}};
const $=s=>document.querySelector(s);
function net(){const o=navigator.onLine,e=$("#net");e.textContent=UI[LANG][o?"on":"off"];e.className="chip"+(o?"":" off")}
function toggleFaq(open){const b=$("#faqBtn"),l=$("#faqList");const o=open??b.getAttribute("aria-expanded")!="true";b.setAttribute("aria-expanded",o);l.hidden=!o}
function setLang(l){LANG=l;localStorage.setItem("lang",l);document.documentElement.lang=l;document.documentElement.dir=l=="ar"?"rtl":"ltr";const u=UI[l];
$("#sub").textContent=u.sub;$("#faqT").textContent="❓ "+u.faq;$("#q").placeholder=u.ph;
$("#faqList").innerHTML=u.q.map(x=>`<button type="button" role="listitem">${x}</button>`).join("");
document.querySelectorAll(".lg").forEach(b=>b.classList.toggle("on",b.dataset.l==l));net();renderStatus()}
document.querySelectorAll(".lg").forEach(b=>b.onclick=()=>setLang(b.dataset.l));
$("#faqBtn").onclick=()=>toggleFaq();
$("#faqList").onclick=e=>{const b=e.target.closest("button");if(b){toggleFaq(false);ask(b.textContent)}};
$("#f").onsubmit=e=>{e.preventDefault();const q=$("#q").value.trim();if(q){ask(q);$("#q").value=""}};
$("#dsnake").onclick=()=>setDemo("snake");$("#dstorm").onclick=()=>setDemo("storm");
addEventListener("online",net);addEventListener("offline",net);
if("serviceWorker"in navigator)navigator.serviceWorker.register("/service-worker.js");
setLang(LANG);addMsg("bot",UI[LANG].hello);loadStatus();loadFaq();
