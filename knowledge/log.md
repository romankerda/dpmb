# Knowledge Log

## 2026-12-05

- Moved login confirmation and cookie/storage saving into `login` immediately after successful authentication, replacing the fixed post-submit sleep; authenticated startup still refreshes its snapshot separately.
- Added conditional login and local persistence of Brno iD cookies, local storage, and session storage, with account/origin validation, private atomic snapshots, optional `SESSION_FILE`, and fallback for expired or invalid state.
- Added the browser session reuse concept, linked it from indexes, and updated runtime, configuration, integration, workflow, and operation documentation with persistence behavior and offline checks.
- Replaced the uninterrupted 660-second item sleep with read-only WebDriver keepalives at intervals of at most 60 sleep seconds to prevent Selenium Grid inactivity expiry while retaining the item delay.
- Documented session cleanup on success and failure, cleanup warning logging, the current label-based transfer loop, and offline regression checks for timing and session lifecycle.

## 2026-12-02

- Created the initial OKF v0.2 knowledge base after inspecting the Python modules, dependency and launch configuration, existing documentation, and repository structure.
- Added eight concepts covering runtime architecture, settings, portal and email integrations, ticket transfers, element waits, retry/logging behavior, and operations.
- Added linked root and section indexes and the root `AGENTS.md` knowledge maintenance instructions.
