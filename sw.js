self.addEventListener('install', event => {
  event.waitUntil(self.skipWaiting());
});

self.addEventListener('activate', event => {
  event.waitUntil(self.clients.claim());
});

const featurePages = {
  home: 'home.html',
  quran: 'quran.html',
  hadith: 'hadith.html',
  tafseer: 'tafseer.html',
  dua: 'dua.html',
  fiqh: 'fiqh.html',
  hajj: 'hajj.html',
  zakat: 'zakat.html',
  wasiyat: 'wasiyat.html',
  roza: 'roza.html',
  about: 'about.html',
  quiz: 'quiz.html'
};

self.addEventListener('fetch', event => {
  const request = event.request;
  const url = new URL(request.url);
  const isHomeDocument = request.mode === 'navigate' &&
    (url.pathname.endsWith('/index.html') || url.pathname.endsWith('/noor-e-islam/'));

  if (!isHomeDocument) return;

  event.respondWith((async () => {
    const response = await fetch(request);
    const contentType = response.headers.get('content-type') || '';
    if (!response.ok || !contentType.includes('text/html')) return response;

    const html = await response.text();
    const injectedScript = `<script>
      (() => {
        const pages = ${JSON.stringify(featurePages)};
        const openFeature = (key) => {
          if (pages[key]) window.location.href = pages[key];
        };
        const attach = () => {
          document.querySelectorAll('.kaabaBg .navlink').forEach(button => {
            const label = button.textContent.trim();
            const key = label.includes('Home') ? 'home' :
              label.includes('Quran Tafseer') ? 'tafseer' :
              label.includes('Quran') ? 'quran' :
              label.includes('Hadith') ? 'hadith' :
              label.includes('Dua') ? 'dua' :
              label.includes('Fiqhi') ? 'fiqh' :
              label.includes('Hajj') ? 'hajj' :
              label.includes('Zakat') ? 'zakat' :
              label.includes('Wasiyat') ? 'wasiyat' :
              label.includes('Roza') ? 'roza' :
              label.includes('About') ? 'about' :
              label.includes('Quiz') ? 'quiz' : '';
            if (!key || button.dataset.separatePageBound) return;
            button.dataset.separatePageBound = 'true';
            button.onclick = null;
            button.addEventListener('click', event => {
              event.preventDefault();
              event.stopImmediatePropagation();
              openFeature(key);
            }, true);
          });
          document.querySelectorAll('#home button.btn').forEach(button => {
            const label = button.textContent.toLowerCase();
            const key = label.includes('quran') ? 'quran' : label.includes('hadith') ? 'hadith' : label.includes('duain') ? 'dua' : '';
            if (!key || button.dataset.separatePageBound) return;
            button.dataset.separatePageBound = 'true';
            button.onclick = null;
            button.addEventListener('click', event => {
              event.preventDefault();
              event.stopImmediatePropagation();
              openFeature(key);
            }, true);
          });
        };
        if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', attach, { once: true });
        else attach();
      })();
    <\/script>`;
    const rewritten = html.replace('</body>', `${injectedScript}</body>`);
    const headers = new Headers(response.headers);
    headers.delete('content-length');
    headers.delete('content-encoding');
    return new Response(rewritten, { status: response.status, statusText: response.statusText, headers });
  })());
});
