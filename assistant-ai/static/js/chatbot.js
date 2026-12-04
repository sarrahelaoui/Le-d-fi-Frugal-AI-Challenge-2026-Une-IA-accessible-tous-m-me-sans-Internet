const UNSURE={en:"I am not sure. I prefer not to guess: call HQ or rephrase.",fr:"Je ne suis pas sûr. Je préfère ne pas inventer : appelez le QG ou reformulez.",ar:"لست متأكداً ولا أريد التخمين: اتصل بالمقر أو أعد الصياغة."};
let FAQ=null;try{FAQ=JSON.parse(localStorage.getItem("faq"))}catch(e){}
async function loadFaq(){try{FAQ=await(await fetch("/api/faq")).json();localStorage.setItem("faq",JSON.stringify(FAQ))}catch(e){}}
const tok=s=>s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f\u064b-\u065f]/g,"").match(/[\p{L}\p{N}]+/gu)||[];
function offline(q){const st=STATUS?STATUS.state:{},tk=tok(q),qn=" "+tk.join(" ")+" ";let best=null,bs=0;
if(FAQ&&FAQ._talk)for(const i in FAQ._talk){const t=FAQ._talk[i];if(Array.isArray(t.kw)&&t.kw.some(p=>{const phrase=tok(p).join(" ");return phrase&&qn.includes(" "+phrase+" ")}))return{answer:t[LANG]||t.en,meta:i+" · offline"}}
if(FAQ)for(const i in FAQ){if(!FAQ[i]||typeof FAQ[i].kw!=="string")continue;const ks=new Set(tok(FAQ[i].kw));const s=tk.filter(w=>ks.has(w)).length;if(s>bs){bs=s;best=i}}
if(!best)return{answer:UNSURE[LANG],meta:"offline"};const f=FAQ[best];
const key=best=="snake_alert"&&!st.snake&&f[LANG+"_no"]?LANG+"_no":LANG;
return{answer:f[key].replace(/\{(\w+)\}/g,(m,k)=>st[k]??"?"),meta:best+" · offline"}}
function hhmm(){return new Date().toLocaleTimeString([],{hour:"2-digit",minute:"2-digit"})}
function addMsg(role,text,meta){const box=document.getElementById("msgs"),m=document.createElement("div");m.className="m "+role;
const b=document.createElement("div");b.className="b";const t=document.createElement("div");t.className="t";
if(text===null)b.innerHTML='<span class="dots"><span></span><span></span><span></span></span>';else b.textContent=text;
t.textContent=hhmm()+(meta?" · "+meta:"");m.append(b,t);box.append(m);box.scrollTop=box.scrollHeight;return{b,t}}
function fill(el,text,meta){el.b.textContent=text;el.t.textContent=hhmm()+(meta?" · "+meta:"");const box=document.getElementById("msgs");box.scrollTop=box.scrollHeight}
async function ask(q){addMsg("user",q);const el=addMsg("bot",null);const t0=performance.now();let r;
try{const res=await fetch("/api/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({q,lang:LANG})});if(!res.ok)throw 0;const d=await res.json();
r={answer:d.answer,meta:d.source?d.source:(d.intent||"?")+" · "+Math.round(d.confidence*100)+"%"}}catch(e){r=offline(q)}
fill(el,r.answer,r.meta+" · "+Math.round(performance.now()-t0)+" ms")}
