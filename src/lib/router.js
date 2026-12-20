import { useEffect, useState, useCallback } from 'react';

const WRITING_PREFIX = '/writing/';

export function parsePath(pathname) {
  if (!pathname || pathname === '/') return { name: 'home', slug: null };
  const match = pathname.match(/^\/(work|writing)\/([^/]+)\/?$/);
  if (!match) return { name: 'missing', slug: pathname.slice(1) };
  return { name: match[1] === 'work' ? 'work' : 'article', slug: match[2] };
}

export function workPath(id) {
  return `/work/${id}/`;
}

function readState(initialPath = '/') {
  if (typeof window === 'undefined') return { route: parsePath(initialPath), flowMode: 'full' };
  return {
    route: parsePath(window.location.pathname),
    backgroundId: window.history.state?.backgroundId ?? null,
    flowMode: window.history.state?.flowMode || 'full',
  };
}

export function useRoute(initialPath) {
  const [state, setState] = useState(() => readState(initialPath));

  useEffect(() => {
    const onPop = () => setState(readState());
    window.addEventListener('popstate', onPop);
    return () => window.removeEventListener('popstate', onPop);
  }, []);

  const navigate = useCallback((path, { flowMode = 'full', backgroundId = null, replace = false } = {}) => {
    const fn = replace ? 'replaceState' : 'pushState';
    window.history[fn]({ flowMode, backgroundId }, '', path);
    setState(readState());
  }, []);

  const back = useCallback(() => {
    window.history.back();
  }, []);

  return { ...state, navigate, back };
}

export function articlePath(slug) {
  return `${WRITING_PREFIX}${slug}/`;
}
