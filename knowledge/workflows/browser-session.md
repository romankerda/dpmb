---
type: workflow
title: Browser Session Reuse
description: Reuse saved Brno iD cookies and browser storage, log in only when required, and save confirmed authenticated state locally.
tags: [workflow, authentication, cookies, selenium, persistence]
generated:
  at: "2026-12-05T09:23:31Z"
---

# Browser Session Reuse

Sources: [dpmb.py](../../dpmb.py), `ensure_logged_in`, and [browser_session.py](../../browser_session.py).

## Startup sequence

1. Navigate to the ticket URL and wait up to 30 seconds for a visible `#ticket-list` (authenticated) or `#SubmitLogin` (login required). Stale elements are retried. An unrecognized page times out rather than being treated as authenticated.
2. If already authenticated, skip restoration and login, preserving the browser's current state.
3. If login is required, load the saved snapshot when available, add unexpired cookies, restore local/session storage on the Brno iD origin, revisit the ticket URL, and check authentication again. Navigation before cookie restoration follows [Selenium's cookie requirements](https://www.selenium.dev/documentation/webdriver/interactions/cookies/).
4. If still at the login form, call `login(driver)`. Immediately after submission, the helper waits for the ticket list to become visible and saves cookies and browser storage itself, before returning or performing any ticket transfers. There is no fixed post-submission sleep. A rejected login propagates without replacing the saved snapshot.
5. On an already authenticated startup, `ensure_logged_in` saves a fresh snapshot before performing ticket transfers; a newly completed login has already saved its snapshot inside `login`.

## Local snapshot

- Default location: `.state/brnoid-session.json` beside the Python modules, independent of the working directory. `SESSION_FILE` can override it; relative overrides resolve from the working directory and `~` is expanded.
- State is stored by Python on the script host, including when Chrome runs remotely. Keep this location persistent across process/container restarts to reuse login.
- JSON format version `1` contains `origin`, `account` (the configured `NAME`), `cookies`, `local_storage`, and `session_storage`. Cookies retain WebDriver attributes, including session cookies without an expiry; web storage contains string key/value maps.
- Only `https://www.brnoid.cz` is supported. A snapshot with another origin/account, malformed content, or an unsupported version is ignored with a warning. A missing file starts normally.
- Expired cookies are skipped. Individual cookies rejected by WebDriver are skipped with a warning; a lost WebDriver session still propagates. JavaScript storage errors fall back to cookies only.
- A new state directory uses mode `0700`. Snapshots are written to a temporary file with mode `0600` and atomically replace the previous file. Filesystem failures produce a warning and let the authenticated run continue; the previous snapshot remains intact when replacement fails.
- `.state/` is ignored by Git. Snapshots contain authentication tokens and are not logged. Keep custom locations outside version control as well.
- Delete the snapshot to discard remembered login; a revoked or expired portal session automatically falls back to login. This saves portal authentication state, not the WebDriver session ID or a complete Chrome profile. Server-side expiry still applies.

Related: [settings](../configuration/settings.md), [portal integration](../integrations/brnoid-portal.md), [ticket transfer](ticket-transfer.md), [operations](../runbooks/operation.md).
