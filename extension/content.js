// Prototype only: intercepts clicks on visibly suspicious links; not a complete browser security boundary.
(function(){document.addEventListener('click',function(e){const a=e.target.closest&&e.target.closest('a[href]');if(!a)return;let u;try{u=new URL(a.href)}catch{return}const host=u.hostname.toLowerCase();const suspicious=u.protocol!=='https:'||host.startsWith('xn--')||host.split('.').length>4||/(login|verify|secure|account|wallet|bank)/.test(host.split('.').slice(0,-2).join('.'));if(suspicious){const go=window.confirm('PAUSE warning: this link has unusual structural characteristics. Its reputation has not been verified.

Host: '+host+'

Cancel to stay here, or OK to continue only if you trust it.');if(!go){e.preventDefault();e.stopImmediatePropagation();}}},true);})();
