#!/usr/bin/env python3
"""Patch 5 (bulkwart-default-de): feste Kontofarben statt Hash-Zufall.

Teil A: Override-Map in generateAvatarColor().
Teil B: onRehydrateStorage im account-store, damit BESTEHENDE Konten die neue
        Farbe bekommen - avatarColor liegt sonst persistiert in localStorage
        ('account-registry') und wird nur bei addAccount() berechnet.
"""

# --- Teil A: lib/account-utils.ts ---------------------------------------
p = 'lib/account-utils.ts'
s = open(p).read()

anchor = """/** Deterministic avatar/accent color from an email string */
export function generateAvatarColor(email: string): string {
  let hash = 0;"""
assert anchor in s, 'Anker (generateAvatarColor) nicht gefunden - Upstream geaendert, Patch anpassen'
assert 'ACCOUNT_COLOR_OVERRIDES' not in s, 'Patch 5A bereits angewandt?'

replacement = """// Patched (bulkwart-default-de): feste Farben pro Postfach. Der Upstream-Hash
// verteilt 12 Farben zufaellig ueber die Adresse - bei aehnlichen Adressen
// landen zwei Konten auf fast gleichen Toenen (orange/amber). Keys lowercase.
const ACCOUNT_COLOR_OVERRIDES: Record<string, string> = {
  'vision@rising-gods.de': '#2563eb',  // blau
  'g.schroejahr@rs-led.de': '#dc2626', // rot
  'info@schroejahr.de': '#eab308',     // gelb
  'georg@schroejahr.de': '#eab308',    // gelb
};

/** Deterministic avatar/accent color from an email string */
export function generateAvatarColor(email: string): string {
  const override = ACCOUNT_COLOR_OVERRIDES[(email || '').trim().toLowerCase()];
  if (override) return override;
  let hash = 0;"""

s = s.replace(anchor, replacement, 1)
open(p, 'w').write(s)
print('5A: account-utils.ts gepatcht')

# --- Teil B: stores/account-store.ts ------------------------------------
p = 'stores/account-store.ts'
s = open(p).read()

assert 'generateAvatarColor' in s, 'generateAvatarColor nicht importiert - Patch anpassen'
assert 'Patched (bulkwart-default-de)' not in s, 'Patch 5B bereits angewandt'

recolor = """        // Patched (bulkwart-default-de): avatarColor wird im Upstream nur einmal
        // bei addAccount() gesetzt und danach persistiert. Ohne Neuberechnung
        // behalten bereits angemeldete Konten ihre alte Hash-Farbe. Idempotent:
        // fuer Adressen ohne Override liefert der Hash dasselbe Ergebnis.
        for (const account of state.accounts) {
          account.avatarColor = generateAvatarColor(account.email || account.username);
        }
"""

if 'onRehydrateStorage' in s:
    # Upstream >= 1.10.0 hat einen eigenen Hook (#950, setzt isConnected/hasError
    # zurueck). Unsere Neuberechnung haengt sich ans Ende dieses Hooks.
    anchor = """            : a
        ));
      },
    }
  )
);"""
    assert s.count(anchor) == 1, f'Anker (Upstream-onRehydrateStorage-Ende) {s.count(anchor)}x statt 1x - Patch anpassen'
    replacement = """            : a
        ));
""" + recolor + """      },
    }
  )
);"""
    mode = 'Upstream-Hook erweitert'
else:
    # Aelteres Upstream ohne eigenen Hook: Hook komplett hinzufuegen.
    anchor = """      name: 'account-registry',
      partialize: (state) => ({
        accounts: state.accounts,
        activeAccountId: state.activeAccountId,
        defaultAccountId: state.defaultAccountId,
      }),"""
    assert anchor in s, 'Anker (persist-config account-registry) nicht gefunden - Upstream geaendert, Patch anpassen'
    replacement = anchor + """
      onRehydrateStorage: () => (state) => {
        if (!state?.accounts) return;
""" + recolor + """      },"""
    mode = 'eigener Hook angelegt'

s = s.replace(anchor, replacement, 1)
open(p, 'w').write(s)
print(f'5B: account-store.ts gepatcht ({mode})')
