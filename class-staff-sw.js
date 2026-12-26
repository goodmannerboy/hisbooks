/* 히즈클래스 관리 · 선생님 폰 알림 일꾼(class-staff-sw.js · 12-26 · CLAUDE.md §8-308)
   홈 화면 앱(class-admin.html)이 «이 폰으로 알림 받기»를 눌렀을 때만 등록합니다(범위 ./class-admin.html · 학생 앱의 class-sw.js 와 따로).
   하는 일은 셋뿐: 알림 띄우기(push) · 누르면 그 질문이나 대화 열기(notificationclick) · 푸시 주소가 바뀌면 다시 구독(pushsubscriptionchange)
   캐시 · fetch 처리 없음(화면은 늘 네트워크에서 그대로 받음)
   ids[0] = 알림 표식: 00000000-0a01- = 질문 · 대화만(시험 알림도) / 00000000-0a02- = 전달 사항 · 상담 기록 · 보고가 듦 */
'use strict';

var TP_T = '확인할 글이 있어요';
var TP_ID = /^00000000-0a0[12]-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;

function tpId(v) {
  return Object.prototype.toString.call(v) === '[object Array]' && typeof v[0] === 'string' && TP_ID.test(v[0]) ? v[0] : '';
}

self.addEventListener('install', function () {
  self.skipWaiting();
});

self.addEventListener('activate', function (e) {
  e.waitUntil(self.clients.claim());
});

// 알림은 늘 띄움(조용한 푸시 없음) · 글이 비거나 깨져도 기본 제목으로 · 꼬리표 = 알림마다 따로(안 읽은 앞 알림을 덮지 않음)
self.addEventListener('push', function (e) {
  var d = {};
  try {
    d = e.data ? e.data.json() : {};
  } catch (x) {
    d = {};
  }
  if (!d || typeof d !== 'object') d = {};
  var id = tpId(d.ids);
  var t = typeof d.t === 'string' && d.t ? d.t.slice(0, 80) : TP_T;
  var b = typeof d.b === 'string' ? d.b.slice(0, 200) : '';
  e.waitUntil(self.registration.showNotification(t, {
    body: b,
    icon: 'app-icon-192.png',
    badge: 'class-badge.png',
    tag: 'tp-' + (id || 'new'),
    lang: 'ko',
    data: { id: id }
  }));
});

// 누르면: 열린 관리 창이 있으면 그 창에 알리고 앞으로 · 없으면 #t=<표식> 으로 새로 엶(화면이 표식으로 무엇인지 서버에 물음)
self.addEventListener('notificationclick', function (e) {
  e.notification.close();
  var id = tpId([e.notification.data && e.notification.data.id]);
  var url = new URL('class-admin.html' + (id ? '#t=' + id : ''), self.registration.scope).href;
  function open() {
    return self.clients.openWindow ? self.clients.openWindow(url) : null;
  }
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(function (list) {
    for (var i = 0; i < list.length; i++) {
      var c = list[i];
      if (/\/class-admin\.html(?:[?#]|$)/.test(c.url) && 'focus' in c) {
        try {
          c.postMessage({ type: 'tp-open', id: id });
        } catch (x) {}
        return c.focus().catch(open);
      }
    }
    return open();
  }));
});

// 푸시 서버가 주소를 바꾸면 같은 열쇠로 다시 구독(저장은 다음에 앱을 열 때 화면이 함)
self.addEventListener('pushsubscriptionchange', function (e) {
  var old = e.oldSubscription;
  var key = old && old.options && old.options.applicationServerKey;
  if (!key) return;
  e.waitUntil(self.registration.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: key }).catch(function () {}));
});
