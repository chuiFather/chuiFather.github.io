// 츄이 시리즈 사이트 동작 (쿠폰 기간·코드 복사·누르면 뛰는 츄이·움직임 끄기). 스크립트가 없어도 글과 링크는 모두 보인다.
(function () {
  var $ = function (q, r) { return Array.prototype.slice.call((r || document).querySelectorAll(q)); };
  var T = window.SITE_TEXT || {};

  // 쿠폰 기간: 한국 시간 날짜로 비교해 지난 것·아직인 것은 숨긴다
  var now = new Date(Date.now() + 9 * 3600 * 1000).toISOString().slice(0, 10);
  $('[data-start]').forEach(function (el) {
    var s = el.dataset.start, e = el.dataset.end;
    el.hidden = !((!s || s <= now) && (!e || now <= e));
  });
  $('[data-empty]').forEach(function (p) { p.hidden = $('#' + p.dataset.empty + ' [data-start]:not([hidden])').length > 0; });

  // 코드 복사: 안 되면 코드를 선택해 둔다
  var status = document.getElementById('status');
  function say(m) { if (status) { status.textContent = ''; setTimeout(function () { status.textContent = m; }, 60); } }
  $('button[data-copy]').forEach(function (b) {
    var label = b.textContent, timer;
    b.addEventListener('click', function () {
      var code = b.dataset.copy;
      var job = navigator.clipboard ? navigator.clipboard.writeText(code) : Promise.reject();
      job.then(function () { return true; }, function () {
        var r = document.createRange(), s = window.getSelection();
        r.selectNodeContents(b.parentNode.querySelector('code')); s.removeAllRanges(); s.addRange(r);
        try { return document.execCommand('copy'); } catch (e) { return false; }
      }).then(function (ok) {
        b.textContent = ok ? T.copied : T.fail;
        b.classList.toggle('done', ok);
        say((ok ? T.copiedSr : T.failSr).replace('{code}', code));
        clearTimeout(timer);
        timer = setTimeout(function () { b.textContent = label; b.classList.remove('done'); }, 1800);
      });
    });
  });

  // 앱의 친구 공유(?from=friend)·콜라보(?from=collab)로 온 사람은 Play 유입 이름을 바꾼다. 정해진 두 값만 받는다
  var from = new URLSearchParams(location.search).get('from');
  if (from === 'friend' || from === 'collab') $('.world a.btn-main').forEach(function (a) { a.href = a.href.replace('_site%26', '_' + from + '%26'); });

  // 누르면 폴짝 (꾸밈이라 마우스·터치만)
  var calm = window.matchMedia('(prefers-reduced-motion: reduce)');
  $('.world .act').forEach(function (el) {
    el.addEventListener('pointerdown', function () {
      if (calm.matches || document.documentElement.classList.contains('stop')) return;
      el.classList.remove('hop'); void el.offsetWidth; el.classList.add('hop');
      var bit = document.createElement('span');
      bit.className = 'bit'; bit.textContent = el.dataset.say || T.woof;
      bit.style.left = (el.offsetLeft + el.offsetWidth * .4) + 'px';
      bit.style.top = el.offsetTop + 'px'; bit.style.bottom = 'auto';
      bit.style.setProperty('--tx', (Math.random() * 60 - 30) + 'px');
      el.parentNode.appendChild(bit);
      setTimeout(function () { bit.remove(); }, 900);
    });
    el.addEventListener('animationend', function (e) { if (e.animationName === 'hop') el.classList.remove('hop'); });
  });

  // 화면 밖 장면은 멈춘다
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { e.target.classList.toggle('still', !e.isIntersecting); }); });
    $('.scene').forEach(function (s) { io.observe(s); });
  }

  // 움직임 끄기 (이 브라우저에 기억)
  $('[data-motion]').forEach(function (b) {
    var root = document.documentElement;
    function show() { var off = root.classList.contains('stop'); b.textContent = off ? T.motionOn : T.motionOff; }
    try { if (localStorage.getItem('motion') === 'off') root.classList.add('stop'); } catch (e) {}
    show();
    b.addEventListener('click', function () {
      root.classList.toggle('stop'); show();
      try { localStorage.setItem('motion', root.classList.contains('stop') ? 'off' : 'on'); } catch (e) {}
    });
  });
})();
