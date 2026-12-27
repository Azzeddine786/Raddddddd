/* This site no longer uses push notifications or a service worker.
   Browsers that installed the old worker fetch this file, cancel the subscription and remove the worker. */
self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (e) {
  e.waitUntil((async function () {
    try { var s = await self.registration.pushManager.getSubscription(); if (s) await s.unsubscribe(); } catch (err) {}
    await self.registration.unregister();
  })());
});
