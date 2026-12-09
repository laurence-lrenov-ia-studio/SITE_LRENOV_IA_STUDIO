/* Curseur L'Rénov IA Studio : point doré + cercle qui suit (ordinateur uniquement) */
(function(){
  if(!window.matchMedia('(hover:hover) and (pointer:fine)').matches) return;
  if(window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var css='html.lr-curseur,html.lr-curseur *{cursor:none!important}'+
    'html.lr-curseur input:not([type=range]):not([type=submit]):not([type=button]):not([type=checkbox]):not([type=radio]),html.lr-curseur textarea{cursor:text!important}'+
    '.lr-c,.lr-t{position:fixed;top:0;left:0;border-radius:50%;pointer-events:none;transform:translate(-50%,-50%);opacity:0}'+
    '.lr-c{width:8px;height:8px;background:#d4893a;z-index:100000;transition:width .25s ease,height .25s ease,background .2s ease,border .2s ease,transform .15s ease,opacity .2s}'+
    '.lr-c.survol{width:48px;height:48px;background:transparent;border:1px solid #e8aa5c}'+
    '.lr-c.clic{transform:translate(-50%,-50%) scale(.7)}'+
    '.lr-t{width:36px;height:36px;border:1px solid #d4893a;z-index:99999;transition:width .3s,height .3s,opacity .3s}'+
    '.lr-t.survol{width:60px;height:60px}'+
    'html.lr-curseur.lr-actif .lr-c{opacity:1}html.lr-curseur.lr-actif .lr-t{opacity:.45}html.lr-curseur.lr-actif .lr-t.survol{opacity:.65}';
  var st=document.createElement('style');st.textContent=css;document.head.appendChild(st);
  var c=document.createElement('div'),t=document.createElement('div');c.className='lr-c';t.className='lr-t';
  function go(){document.body.appendChild(c);document.body.appendChild(t);document.documentElement.classList.add('lr-curseur');}
  if(document.body)go();else document.addEventListener('DOMContentLoaded',go);
  var x=-100,y=-100,tx=-100,ty=-100,cible='a,button,[role=button],[data-aller],[data-p],[data-metier],label,select,summary,input[type=range],input[type=submit],.card,.hc-carte,.c2-carte';
  document.addEventListener('mousemove',function(e){x=e.clientX;y=e.clientY;c.style.left=x+'px';c.style.top=y+'px';document.documentElement.classList.add('lr-actif');
    var h=e.target.closest&&e.target.closest(cible);c.classList.toggle('survol',!!h);t.classList.toggle('survol',!!h);},{passive:true});
  document.addEventListener('mouseleave',function(){document.documentElement.classList.remove('lr-actif')});
  document.addEventListener('mousedown',function(){c.classList.add('clic')});
  document.addEventListener('mouseup',function(){c.classList.remove('clic')});
  (function suit(){tx+=(x-tx)*.12;ty+=(y-ty)*.12;t.style.left=tx+'px';t.style.top=ty+'px';requestAnimationFrame(suit);})();
})();
