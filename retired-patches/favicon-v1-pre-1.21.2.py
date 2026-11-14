p = 'app/api/favicon/route.ts'
s = open(p).read()
MARKER = 'Patched (bulkwart-default-de)'
assert MARKER not in s, 'Favicon-Patch bereits angewandt'
anchor = """    const upstream = await fetch(
      `https://icons.duckduckgo.com/ip3/${encodeURIComponent(normalizedDomain)}.ico`,
      { signal: AbortSignal.timeout(5000) }
    );"""
assert s.count(anchor) == 1, 'Anker (DDG-fetch) nicht gefunden - Upstream geaendert, Patch anpassen'
assert 'function isValidDomain' in s, 'isValidDomain fehlt - Patch anpassen'
assert 'function rasterFaviconType' in s, 'rasterFaviconType fehlt - Patch anpassen'
guard = open('lib/security/url-guard.ts').read()
assert 'export async function fetchPublicUrl' in guard, 'fetchPublicUrl fehlt in lib/security/url-guard.ts - Patch anpassen'

import_anchor = "import { NextRequest, NextResponse } from 'next/server';\n"
assert s.startswith(import_anchor), 'Import-Anker nicht gefunden - Patch anpassen'
s = s.replace(import_anchor, import_anchor + "import { fetchPublicUrl } from '@/lib/security/url-guard';\n", 1)

replacement = """    let upstream: Response | null = await fetchDirectFavicon(normalizedDomain);
    if (!upstream) upstream = await fetch(
      `https://icons.duckduckgo.com/ip3/${encodeURIComponent(normalizedDomain)}.ico`,
      { signal: AbortSignal.timeout(5000) }
    );"""
helper = """

// Patched (bulkwart-default-de): try the domain's own /favicon.ico first,
// DuckDuckGo only as fallback. The domain comes from a mail sender, so the
// fetch goes through the rebinding-safe fetchPublicUrl (private, loopback and
// CGNAT targets are refused at connect time) and every redirect hop is
// re-validated. Only raster types pass, anything else falls back to DDG.
async function fetchDirectFavicon(domain: string): Promise<Response | null> {
  let url = `https://${domain}/favicon.ico`;
  try {
    for (let i = 0; i < 3; i++) {
      const res = await fetchPublicUrl(url, { signal: AbortSignal.timeout(4000) });
      if (res.status >= 300 && res.status < 400) {
        const loc = res.headers.get('location');
        await res.body?.cancel().catch(() => {});
        if (!loc) return null;
        const next = new URL(loc, url);
        if (next.protocol !== 'https:' || !isValidDomain(next.hostname)) return null;
        url = next.toString();
        continue;
      }
      if (!res.ok || !rasterFaviconType(res.headers.get('content-type'))) {
        await res.body?.cancel().catch(() => {});
        return null;
      }
      return res as unknown as Response;
    }
  } catch {}
  return null;
}"""
s = s.replace(anchor, replacement, 1) + helper
open(p, 'w').write(s)
print('favicon route patched (fetchPublicUrl)')
