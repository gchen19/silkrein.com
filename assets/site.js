{
// tabs, with arrow keys
const tabs=[...document.querySelectorAll('[role=tab]')];
const pick=t=>tabs.forEach(x=>{const on=x===t;x.setAttribute('aria-selected',on);x.tabIndex=on?0:-1;document.getElementById(x.getAttribute('aria-controls')).hidden=!on});
tabs.forEach((t,i)=>{
 t.addEventListener('click',()=>pick(t));
 t.addEventListener('keydown',e=>{const d={ArrowRight:1,ArrowLeft:-1}[e.key];if(!d)return;e.preventDefault();const n=tabs[(i+d+tabs.length)%tabs.length];pick(n);n.focus()});
});
// copy buttons
document.querySelectorAll('[data-copy]').forEach(b=>b.addEventListener('click',async()=>{
 const old=b.textContent;
 try{await navigator.clipboard.writeText(document.getElementById(b.dataset.copy).textContent.trim());b.textContent='Copied'}catch(e){b.textContent='Select it to copy'}
 setTimeout(()=>b.textContent=old,1600);
}));
// one recording plays at a time
const vids=[...document.querySelectorAll('video')];
vids.forEach(v=>v.addEventListener('play',()=>vids.forEach(o=>o!==v&&o.pause())));
}
