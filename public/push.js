/* The Blue Hour — opt-in Web Push. Subscription data never leaves the browser automatically. */
(()=>{
'use strict';
const $=id=>document.getElementById(id);
const status=$('bh-push-status'), enable=$('bh-push-enable'), exportBtn=$('bh-push-export'), disable=$('bh-push-disable'), panel=$('bh-push-enrollment'), code=$('bh-push-code');
if(!status)return;
let reg=null, sub=null, busy=false, ready=false;
const supported=window.isSecureContext && 'serviceWorker' in navigator && 'PushManager' in window && 'Notification' in window;
const key=window.BH_PUSH_PUBLIC_KEY||'';
function bytes(s){const raw=atob(s.replace(/-/g,'+').replace(/_/g,'/')+'='.repeat((4-s.length%4)%4));return Uint8Array.from(raw,c=>c.charCodeAt(0));}
function keyMatches(s){try {const a=new Uint8Array(s.options.applicationServerKey);const b=bytes(key);return a.length===b.length&&a.every((v,i)=>v===b[i]);}catch(_){return false;}}
function conceal(){panel.hidden=true;code.value='';}
function update(){
 const validKey=/^[A-Za-z0-9_-]{87}$/.test(key);
 enable.disabled=busy||!ready||!validKey||!supported||!!sub||(supported&&Notification.permission==='denied');
 exportBtn.hidden=!sub||!keyMatches(sub);disable.hidden=!sub;
 disable.disabled=busy;exportBtn.disabled=busy;
 if(!supported)status.textContent='Push is unavailable here. On iPhone, install the app from Safari and open it from your Home Screen (iOS 16.4 or later).';
 else if(!validKey)status.textContent='Not configured yet. Set up the public notification key and redeploy.';
 else if(!ready)status.textContent='Preparing notifications. If this persists, reload while online.';
 else if(sub&&!keyMatches(sub))status.textContent='The server key changed. Disable this device and enroll again.';
 else if(sub)status.textContent='This device is subscribed. Complete GitHub enrollment with the private code; permission alone does not activate delivery.';
 else if(Notification.permission==='denied')status.textContent='Permission is blocked. Change this app’s notification permission in device or browser settings.';
 else status.textContent='Ready to enroll this device. Notifications are optional.';
}
if(supported){navigator.serviceWorker.ready.then(async r=>{reg=r;sub=await reg.pushManager.getSubscription();ready=true;update();}).catch(()=>{status.textContent='Notification setup unavailable. Reload online.';});}
enable.addEventListener('click',async()=>{
 if(!reg||busy||!ready||sub)return;busy=true;update();
 try { // Must invoke subscription immediately within the user's click gesture.
   sub=await reg.pushManager.subscribe({userVisibleOnly:true,applicationServerKey:bytes(key)});
   busy=false;update();showCode();
 } catch(_){busy=false;update();status.textContent='Subscription was not completed. Check permissions, install the app if on iPhone, and try again.';}
});
function showCode(){if(!sub||!keyMatches(sub))return;code.value=JSON.stringify(sub.toJSON());panel.hidden=false;}
exportBtn.addEventListener('click',showCode);
$('bh-push-hide').addEventListener('click',conceal);
$('bh-push-copy').addEventListener('click',async()=>{try{await navigator.clipboard.writeText(code.value);status.textContent='Enrollment code copied. Paste it only into the GitHub secret.';}catch(_){code.focus();code.select();status.textContent='Select and copy the enrollment code manually.';}});
disable.addEventListener('click',async()=>{if(!sub||busy)return;busy=true;update();try{if(!await sub.unsubscribe())throw Error();sub=null;conceal();busy=false;update();status.textContent='Disabled on this device. Also set ENABLE_WEB_PUSH to false and delete the old subscription secret if you no longer want delivery.';}catch(_){busy=false;update();status.textContent='Could not unsubscribe. Try again online.';}});
$('bh-app-dialog').addEventListener('close',conceal);
update();
})();
