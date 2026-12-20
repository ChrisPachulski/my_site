import { useEffect, useRef } from 'react';
import { articlePath, workPath } from '../lib/router.js';
import { getPost } from '../lib/blog.js';

const HOME_TITLE = 'Chris Pachulski · Agent Systems & Data Platforms';
// Route-dependent head tags the build writes into each URL's own HTML file.
const HEAD_TAGS = 'meta[name="author"], meta[name="description"], meta[name="robots"], link[rel="canonical"], meta[property^="og:"], meta[name^="twitter:"], script[type="application/ld+json"]';


export function useRouteMetadata(route, work) {
  const headUrl = useRef(null);
  useEffect(() => {
    const post = route.name === 'article' ? getPost(route.slug) : null;
    const item = work ?? post;
    document.title = route.name === 'home' ? HOME_TITLE
      : item ? `${item.title} · ${item.author || 'Chris Pachulski'}` : 'Not Found · Chris Pachulski';
    const url = work ? workPath(work.id) : post ? articlePath(post.slug)
      : route.name === 'home' ? '/' : '/404.html';
    if (headUrl.current === null) headUrl.current = url;  // first page: the served head already matches
    if (url === headUrl.current) return;
    const ctrl = new AbortController();
    fetch(url, { signal: ctrl.signal })
      .then((r) => (r.ok ? r.text() : Promise.reject(new Error(r.status))))
      .then((html) => {
        if (ctrl.signal.aborted) return;
        const next = new DOMParser().parseFromString(html, 'text/html').head;
        document.head.querySelectorAll(HEAD_TAGS).forEach((el) => el.remove());
        document.head.append(...next.querySelectorAll(HEAD_TAGS));
        headUrl.current = url;
      })
      .catch(() => {});  // offline or superseded: keep the old tags
    return () => ctrl.abort();
  }, [route.name, route.slug, work]);
}
