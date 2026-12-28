/** Āyla Printworks browser SDK. No credentials, cookies, uploads, or background requests. */
export const PRINTWORKS_ORIGIN='https://studio.aylaprintworks.com';
const MAX=24*1024*1024;
const routes={frame:'/frames',print:'/prints',mini:'/mini',magazine:'/studio'};
export const version='0.1.0';
export function printworksUrl(product='frame'){
 if(!Object.hasOwn(routes,product))throw new TypeError('Unknown Printworks product');
 const u=new URL(routes[product],PRINTWORKS_ORIGIN);u.searchParams.set('cp_src','ayla');u.searchParams.set('cp_ch','ai_builder');u.searchParams.set('utm_source','printworks_sdk');return u.href;
}
/** Use inside a visible, user-initiated click. `files` is a Blob or array of Blobs, or an async function producing them. */
export function openPrintworks({product='frame',files,test=false}={}){
 if(typeof window==='undefined'||!window.isSecureContext) return Promise.reject(new Error('Use a secure browser page (HTTPS or localhost).'));
 if(navigator.userActivation && !navigator.userActivation.isActive) return Promise.reject(new Error('Open Printworks only after the customer clicks the print button.'));
 const u=new URL(printworksUrl(product));const token=crypto.randomUUID();
 if(!/^https?:\/\//.test(location.origin))return Promise.reject(new Error('Use a secure web origin.'));
 u.searchParams.set('cp_app','1');if(test===true)u.searchParams.set('cp_qa','1');u.hash=new URLSearchParams({ayla_app:token,source:location.origin}).toString();
 return new Promise((resolve,reject)=>{
  let child,arrays,ready=false,sent=false,done=false;
  const finish=(err)=>{if(done)return;done=true;clearTimeout(timer);window.removeEventListener('message',onMessage);arrays=null;err?reject(err):resolve({status:'preview-imported',product});};
  const send=()=>{if(done||!ready||!arrays||sent||!child)return;sent=true;try{child.postMessage({type:'ayla-app-files',token,files:arrays},PRINTWORKS_ORIGIN,arrays)}catch{finish(new Error('Could not transfer the preview. Use the manual import link.'))}};
  function onMessage(e){if(done||e.origin!==PRINTWORKS_ORIGIN||e.source!==child||e.data?.token!==token)return;if(e.data.type==='ayla-app-ready'){ready=true;send()}else if(e.data.type==='ayla-app-ack'&&sent)finish();else if(e.data.type==='ayla-app-error'&&sent)finish(new Error('Printworks could not import these files. Use the manual import link.'))}
  window.addEventListener('message',onMessage);const timer=setTimeout(()=>finish(new Error('The preview did not connect. Use the manual import link; no order was placed.')),90000);
  try{child=window.open(u.href,'_blank')}catch{finish(new Error('Your browser blocked the preview.'));return}
  if(!child){finish(new Error('Your browser blocked the preview.'));return}
  Promise.resolve().then(()=>typeof files==='function'?files():files).then(async value=>{
   if(done)return;const list=Array.isArray(value)?value:[value];const limit=product==='mini'?23:product==='magazine'?39:1;
   if(!list.length||list.length>limit||(limit>1&&list.length<2))throw new Error(limit>1?`Use 2–${limit} ordered pages.`:'Choose one photograph or artwork.');
   let size=0; for(const b of list){if(!(b instanceof Blob)||!['image/jpeg','image/png'].includes(b.type)||b.size<=0)throw new Error('Use JPEG or PNG image files.');size+=b.size;if(size>MAX)throw new Error('Choose files totaling no more than 24 MB.');}
   arrays=await Promise.all(list.map(b=>b.arrayBuffer()));send();
  }).catch(err=>finish(err instanceof Error?err:new Error('Could not prepare the preview.')));
 });
}
