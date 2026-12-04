/* "Tell me on Instagram" links: once the site's feedback form is switched on (assets/config.js api),
   send people to the form instead, with the place filled in. Until then the Instagram link just works. */
(function(){
  var C=window.KC_CONFIG||{};if(!(C.api||'').trim())return;
  var root=(document.querySelector('link[rel=icon]')||{}).getAttribute?document.querySelector('link[rel=icon]').getAttribute('href').replace('icon-192.png',''):'../';
  document.querySelectorAll('a.kc-fix').forEach(function(a){
    a.href=root+'?feedback='+encodeURIComponent(a.getAttribute('data-place')||'')+'#plan';
    a.removeAttribute('target');a.removeAttribute('rel');a.textContent='Tell me here';
  });
})();
