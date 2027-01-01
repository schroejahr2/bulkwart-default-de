# Ausgemusterte Patches

Diese Patches liefen bis Bulwark 1.8.1 im Build-Workflow und sind seit
**1.9.x upstream enthalten**. Sie werden hier aufbewahrt, falls Upstream
eine Aenderung zurueckdreht — nicht wieder einbauen, ohne vorher gegen den
aktuellen Upstream-Stand zu pruefen.

| Datei | Was es war | Upstream-Ersatz |
|---|---|---|
| `patch6.py`  | iOS-Auto-Zoom in Eingabefeldern | in 1.9.0 |
| `patch7.py`  | Unified-Reload: leere Liste nach Refresh | in 1.9.0 |
| `patch8.py`  | Konto-Scope fuer Email-IDs (Id-Kollision) | #847 — deckt mehr ab (Identitaetsvergleich + Stamp-Match statt bare-id, kein stiller Client-Fallback) |
| `patch9.py`  | Signatur bei wiedergeoeffneten Entwuerfen | in 1.9.0 |
| `patch10.py` | Anhaenge bei wiedergeoeffneten Entwuerfen | in 1.9.0 |
| `patch11.py` | Draft-Replace-Save ohne Datenverlust | in 1.9.0 |
| `patch13.py` | Einladungs-Banner kontoscharf parsen | in 1.9.0 |
| `patch14.py` | PDF-Vorschau: Bytes statt `blob:`-URL (CSP) | #871 — identische Loesung inkl. Begruendung im Code |
| `totp-toggle.step.yml` | Manuellen 2FA-Toggle auf der Login-Seite entfernen | Env-Var `LOGIN_SHOW_TOTP=false` (1.9.x) — in `.env.local` auf rg-storage gesetzt |

Aktiv bleiben im Workflow: Server-URL-Anzeige (Org-Trennung), Favicon-Route
(Absender-Domain direkt, DDG nur Fallback), Patch 5 (feste Kontofarben),
Patch 12 (PDF-Vorschau in installierten PWA-Fenstern).

## Korrektur 27.08.2026: Patch 12 gehoert NICHT hierher

Patch 12 war beim Aufraeumen als "ohnehin wirkungslos" mit ausgemustert worden.
Das war falsch. Richtig ist: Patch 12 *allein* war wirkungslos, solange die
eigene CSP den pdf.js-Pfad blockierte (das loeste erst Patch 14 / upstream #871).
Seit #871 upstream ist, ist Patch 12 der einzige, der den Pfad ueberhaupt
aktiviert: Upstream schaltet nur bei iOS und bei `pdfViewerEnabled === false`
auf pdf.js um; ein installiertes PWA-Fenster meldet aber weiterhin `true`,
waehrend Chromium dort keinen PDF-Viewer bereitstellt -> leeres `<iframe>`.
Patch 12 ergaenzt die `display-mode`-Erkennung und ist damit wieder im Workflow.

## 01.11.2026: Patch 12 auf Upstream-Helper umgestellt (v2)

Upstream hat seit 1.16 `isStandaloneDisplayMode()` in `lib/standalone-display.ts`
(#865; standalone / fullscreen / window-controls-overlay + `navigator.standalone`,
SSR-sicher), nutzt ihn aber nur fuer `window.open`, nicht fuer die PDF-Weiche.
Patch 12 v2 importiert den Helper und ergaenzt nur `if (isIOS || isStandaloneDisplayMode())`.
Die alte Fassung mit eigener display-mode-Erkennung liegt als `patch12-v1.py` hier.
`minimal-ui` faellt dabei weg — irrelevant, das Manifest setzt `display: "standalone"`.

Fuer den geplanten Upstream-PR: drei Tests mocken `@/lib/standalone-display` nur mit
`canOpenUrlInNewWindow` (`file-preview-modal-history`, `files-overlays-focus`,
`preview-shell`) und brauchen zusaetzlich `isStandaloneDisplayMode: () => false`,
sonst 16 rote Tests. Mit ergaenzten Mocks: 111/111 gruen (gegen 1.19.1).

## 14.11.2026: Favicon-Patch an Upstream 1.21.2 angepasst

Upstream 1.21.2 (Security-Review) hat den DDG-Abruf in `app/api/favicon/route.ts` um
`redirect: 'error'` ergänzt, der Body wird jetzt über `readBodyCapped(upstream, MAX_ICON_BYTES)`
auf 256 KB gedeckelt und die Route ist nur noch für angemeldete Nutzer erreichbar.
Der alte Anker passte nicht mehr, der tägliche Build brach ab 13.11. ab.

- Anker und Ersetzung tragen jetzt `redirect: 'error'` (DDG-Fallback behält den Schutz).
- Neuer Guard: `readBodyCapped(upstream, MAX_ICON_BYTES)` muss existieren. Der Direktabruf
  läuft über dieselbe Variable, damit gilt der Größendeckel auch für ihn.
- Alte Fassung: `favicon-v1-pre-1.21.2.py`.

## 26.12.2026: Patch 5 (Kontofarben) auf v2 umgestellt

Upstream vergibt Kontofarben seit 1.22.2 (#1968) per `pickAccountColor()` statt per Hash
und färbt rote oder zu ähnliche Bestandskonten einmalig um. `account-store.ts` importiert
`generateAvatarColor` nicht mehr, der tägliche Build war deshalb seit 03.12. rot.

- v2 gibt nur den Adressen in `ACCOUNT_COLOR_OVERRIDES` ihre feste Farbe, beim Hinzufügen
  und beim Laden. Alle anderen Konten behalten die Upstream-Farbe.
- Geprüft gegen 1.25.2: alle vier Patches greifen, `tsc --noEmit` ohne Fehler
  (braucht `NODE_OPTIONS=--max-old-space-size=8192`), 407 Tests grün.
- Alte Fassung: `patch5-v1.py`.

## 29.12.2026: an Upstream 1.26.3 angepasst, Patch 12 ausgemustert

Der tägliche Build war seit 27.12. rot (Upstream 1.26.x).

- **Patch 12 (PDF in der PWA) raus:** Upstream zeigt PDFs seit 1.26.0 überall mit dem eigenen
  pdf.js-Viewer (`PdfView`). Ein `<iframe>` für PDFs gibt es in `file-preview-modal.tsx` nicht mehr.
  Der Browser-Viewer wird nur noch zum Drucken benutzt. Letzte Fassung: `patch12-v2.py`.
- **Favicon:** `isValidDomain()` heißt upstream jetzt `publicDomain()` (`lib/security/public-domain.ts`)
  und lehnt zusätzlich lokale Namen ab. Guard und Redirect-Prüfung nutzen es.
- **Patch 5 (Kontofarben):** nur der Import-Anker in `account-store.ts` geändert (`MAX_ACCOUNT_SLOTS`
  kam dazu), Verhalten gleich.
- Geprüft gegen 1.26.3: alle drei Patches greifen, `tsc --noEmit` ohne Fehler, 6335 von 6338 Tests grün.
  Die drei roten prüfen genau das Upstream-Verhalten, das die Patches ersetzen: Servername in den
  Kontoeinstellungen, Favicon nur über DuckDuckGo, Liste der Ausgangsadressen.

## 01.01.2027: an Upstream 1.26.4 angepasst, Anker robuster

Der tägliche Build war seit 31.12. rot: Upstream holt Absender-Icons jetzt über
`faviconUpstreamUrl()` (`FAVICON_UPSTREAM_URL`), und der Import in `account-store.ts` hat sich geändert.

- **Favicon:** ersetzt nur noch den Anfang `const upstream = await fetch(`, die Argumente bleiben die
  von Upstream. Im Modus „kein Drittanbieter-Verkehr" entfällt der Direktabruf.
- **Patch 5 (Kontofarben):** der Import-Anker hängt nur noch am Modulnamen `@/lib/account-utils`.
- Geprüft gegen 1.26.4: alle drei Patches greifen, `tsc --noEmit` ohne Fehler, 6493 Tests grün, die
  drei bekannten roten wie bei 1.26.3.
