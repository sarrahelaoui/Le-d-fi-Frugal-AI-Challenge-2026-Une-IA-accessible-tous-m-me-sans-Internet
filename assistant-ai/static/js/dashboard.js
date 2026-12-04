let LANG=localStorage.getItem("lang")||"en",STATUS=null;
try{STATUS=JSON.parse(localStorage.getItem("st"))}catch(e){}
async function loadStatus(){try{const r=await fetch("/api/status");STATUS=await r.json();localStorage.setItem("st",JSON.stringify(STATUS))}catch(e){}renderStatus()}
async function setDemo(k){const v=!(STATUS&&STATUS.state[k]);try{const r=await fetch("/api/state",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({[k]:v})});STATUS=await r.json();localStorage.setItem("st",JSON.stringify(STATUS))}catch(e){}renderStatus()}
function renderStatus(){if(!STATUS)return;const s=STATUS.state;
document.getElementById("alerts").innerHTML=STATUS.alerts.map(a=>`<div class="${a.level}">${a.level=="danger"?"⚠ ":""}${a.msg[LANG]}</div>`).join("");
document.getElementById("stats").innerHTML=`<span>🌡 ${s.temp}°C</span><span>💧 ${s.water} L</span><span>🔋 ${s.battery}%</span>`}
