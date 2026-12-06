const D=document,Q=(e,s)=>e.querySelector(s),A=(e,s)=>e.querySelectorAll(s),C=t=>D.createElement(t),sa=(e,k,v)=>e.setAttribute(k,v);
function cp(t,e,s,ok,fl){const fb=()=>{e.focus();const r=D.createRange();r.selectNodeContents(e);const g=getSelection();if(g){g.removeAllRanges();g.addRange(r);}s.textContent=fl;};if(!navigator.clipboard?.writeText){fb();return;}navigator.clipboard.writeText(t).then(()=>s.textContent=ok,fb);}
A(D,'.component:not([data-fixed-theme])').forEach(sec=>{
  const f=Q(sec,'iframe.example'),det=Q(sec,'.example-source'),h=Q(sec,'h2');
  if(!f||!det)return;
  const bar=C('div'),grp=C('div'),lbl=C('span');
  bar.className='example-tools';grp.className='theme-toggle';sa(grp,'role','group');
  sa(grp,'aria-label','Preview theme for '+(h?h.textContent:'component'));lbl.textContent='Theme:';grp.append(lbl);
  const setT=t=>{try{const d=f.contentDocument,r=d&&d.documentElement;if(!r)return;t==='auto'?r.removeAttribute('data-rp-theme'):sa(r,'data-rp-theme',t);if(d.body)f.style.height=Math.ceil(d.body.getBoundingClientRect().height)+'px';}catch{}};
  [['auto','OS'],['light','Light'],['dark','Dark']].forEach(([m,t],i)=>{const b=C('button');b.type='button';b.textContent=t;sa(b,'aria-pressed',i?'false':'true');b.dataset.themeMode=m;b.onclick=()=>{A(grp,'button').forEach(x=>sa(x,'aria-pressed',String(x===b)));setT(m);};grp.append(b);});
  f.addEventListener('load',()=>{const a=Q(grp,'[aria-pressed=true]');if(a)setT(a.dataset.themeMode||'auto');});
  bar.append(grp);det.parentNode.insertBefore(bar,det);
});
A(D,'.example-source').forEach(src=>{
  const k=Q(src,'code'),st=Q(src,'[role="status"]'),c=Q(src,'[data-copy-example]'),d=Q(src,'[data-download-example]');
  c.hidden=false;c.onclick=()=>cp(k.textContent,k.parentElement,st,'HTML copied.','HTML selected. Copy manually.');
  d.hidden=false;d.onclick=()=>{const sec=src.closest('.component'),doc=new DOMParser().parseFromString(Q(sec,'iframe').srcdoc,'text/html'),base=Q(D,'link[rel="canonical"]').href;for(const l of A(doc,'link[rel="stylesheet"]'))l.href=new URL(l.getAttribute('href'),base).href;const u=URL.createObjectURL(new Blob(['<!doctype html>\n',doc.documentElement.outerHTML],{type:'text/html'})),a=C('a');a.href=u;a.download=Q(sec,'h2').id+'.html';a.click();setTimeout(()=>URL.revokeObjectURL(u),1000);};
});
