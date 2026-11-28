/* The Blue Hour V5.0 — install and offline controls. No notifications or external service calls. */
(() => {
'use strict';
const dialog=document.getElementById('bh-app-dialog');
const status=document.getElementById('bh-app-status');
const install=document.getElementById('bh-install');
const help=document.getElementById('bh-install-help');
const banner=document.getElementById('bh-offline-banner');
let deferred=null, ready=false, fallback=false, unavailable=false;
const standalone=()=>window.matchMedia('(display-mode: standalone)').matches||navigator.standalone===true;
function update(){
  banner.hidden=navigator.onLine&&!fallback;
  status.textContent=!navigator.onLine||fallback ? 'Offline copy / Reconnect and refresh for the latest edition.' : unavailable ? 'Offline setup unavailable / Online reading still works.' : ready ? 'Offline reader ready / Recent editions saved on this device.' : 'Offline reader not ready / Keep this page open while it prepares.';
  if(standalone()){install.hidden=true;help.textContent='The Blue Hour is open as an installed web app.';}
}
window.addEventListener('online',update);window.addEventListener('offline',update);
window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();deferred=e;if(!standalone())install.hidden=false;});
window.addEventListener('appinstalled',()=>{deferred=null;install.hidden=true;help.textContent='The Blue Hour has been installed.';});
install.addEventListener('click',async()=>{if(!deferred)return;try{await deferred.prompt();await deferred.userChoice;}catch(_){}finally{deferred=null;install.hidden=true;}});
document.querySelectorAll('[data-bh-app]').forEach(b=>b.addEventListener('click',()=>{update();if(typeof dialog.showModal==='function')dialog.showModal();else dialog.setAttribute('open','');}));
dialog.querySelector('[data-bh-close]').addEventListener('click',()=>{if(dialog.close)dialog.close();else dialog.removeAttribute('open');});
document.getElementById('bh-refresh').addEventListener('click',()=>location.reload());
if('serviceWorker' in navigator && window.isSecureContext){
  navigator.serviceWorker.addEventListener('message',e=>{if(e.data?.type==='BH_OFFLINE_COPY'){fallback=true;update();}});
  navigator.serviceWorker.register('./sw.js',{updateViaCache:'none'}).then(()=>navigator.serviceWorker.ready).then(()=>{ready=true;update();}).catch(()=>{unavailable=true;update();});
} else {unavailable=true;}
update();
})();
