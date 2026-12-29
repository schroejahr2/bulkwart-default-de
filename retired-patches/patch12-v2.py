#!/usr/bin/env python3
"""Patch 12 (v2): PDF-Vorschau in der installierten PWA ist weiss.

Chromium stellt den eingebauten PDF-Viewer in Standalone-App-Fenstern
(installierte PWA) nicht bereit - ein <iframe> mit blob:-PDF bleibt dort
leer. navigator.pdfViewerEnabled spiegelt aber nur die Browser-Einstellung
und meldet auch im PWA-Fenster true, deshalb greift Bulwarks Detection nicht
(fuer iOS/Android nutzen sie laengst den pdf.js-Canvas-Pfad, der
Desktop-Standalone-Fall fehlt).

v2 (01.11.2026): Upstream hat seit 1.16 selbst isStandaloneDisplayMode() in
lib/standalone-display.ts (#865, standalone/fullscreen/window-controls-overlay
+ navigator.standalone, SSR-sicher). Statt eigener display-mode-Erkennung nur
noch diesen Helper in der PDF-Weiche mitnutzen. Gleiche Aenderung ist als
Upstream-PR vorgesehen - danach kann der Patch raus.
"""
import sys
from pathlib import Path

root = Path(sys.argv[1])
check = '--check' in sys.argv

REPLACEMENTS = [
    (
        'components/files/file-preview-modal.tsx',
        'import { canOpenUrlInNewWindow } from "@/lib/standalone-display";',
        'import { canOpenUrlInNewWindow, isStandaloneDisplayMode } from "@/lib/standalone-display";',
    ),
    (
        'components/files/file-preview-modal.tsx',
        """    if (isIOS) {
      setPdfInlineSupported(false);
    } else if (typeof nav.pdfViewerEnabled === "boolean") {""",
        """    // Patched (bulkwart-default-de): installed app windows don't get
    // Chromium's built-in PDF viewer - the <iframe> stays blank - while
    // pdfViewerEnabled still reports the browser-level setting (true).
    if (isIOS || isStandaloneDisplayMode()) {
      setPdfInlineSupported(false);
    } else if (typeof nav.pdfViewerEnabled === "boolean") {""",
    ),
]

helper = (root / 'lib/standalone-display.ts').read_text()
assert 'export function isStandaloneDisplayMode(' in helper, \
    'isStandaloneDisplayMode fehlt in lib/standalone-display.ts - Patch anpassen'

for rel, old, new in REPLACEMENTS:
    p = root / rel
    src = p.read_text()
    n = src.count(old)
    assert n == 1, f"{rel}: Anker {n}x statt 1x gefunden: {old[:60]!r}"
    if check:
        print(f"ok  {rel}: 1x {old.splitlines()[0][:60]}")
    else:
        p.write_text(src.replace(old, new))
        print(f"patched  {rel}")

if check:
    print("--check: alle Anker eindeutig, nichts geschrieben.")
