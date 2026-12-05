---
type: runbook
title: Running and Diagnosing the Automation
description: Run the automation with its declared Python dependencies and inspect logs and integration settings to diagnose failures.
tags: [runbook, operations, troubleshooting]
generated:
  at: "2026-12-05T08:59:52Z"
---

# Running and Diagnosing the Automation

Sources: [start.sh](../../start.sh), [pyproject.toml](../../pyproject.toml), [.python-version](../../.python-version), [dpmb.py](../../dpmb.py), [mail.py](../../mail.py).

## Prepare and launch

1. Use Python `>=3.12` (the repository's version file selects `3.12`) and `uv` for the supplied launch command.
2. Supply `NAME`, `PASSW`, and, for the default remote mode, `HOST` through the environment or dotenv; supply `PASSW_MAIL` for failure notifications. See [settings](../configuration/settings.md).
3. Provide a Selenium endpoint supporting Chrome for default execution. `DEBUG=True` instead invokes local Chrome and bypasses retries.
4. Run from the repository root:

   ```sh
   uv run python dpmb.py
   ```

   The provided deployment launcher assumes a checkout at `/app/dpmb`:

   ```sh
   bash start.sh
   ```

- Launching performs real portal clicks and can send failure email; the code has no dry-run mode.
- Inspect the dated file under `logs/` and captured stdout; the logger does not capture every print.
- Normal non-debug completion logs `finished normally`; confirm portal state separately because the script has no outcome assertion.
- Login is reused automatically from `.state/brnoid-session.json` beside the script. For the supplied deployment layout this is `/app/dpmb/.state/brnoid-session.json`. Preserve that directory across deployments, or set `SESSION_FILE` to a persistent path on the Python host. Saved state is written after successful login or authenticated startup in both local and remote mode. See [browser session reuse](../workflows/browser-session.md).

## Diagnose

| Symptom | Checks based on implementation |
| --- | --- |
| Driver creation fails | Check `HOST`, remote Selenium availability and Chrome support; check local Chrome setup if debugging |
| Login fails or ticket controls time out | Check credential variable presence and compare current portal DOM with the [documented selectors](../integrations/brnoid-portal.md) |
| Login is requested every run | Check that `Saved browser session` is logged, the session file persists and is writable, and `NAME` has not changed. Corrupt/incompatible state is ignored; expired or revoked sessions require a new login. Delete the file to reset remembered state |
| Neither ticket list nor login form becomes visible | Inspect portal redirects and DOM selectors; an unknown page times out without saving authentication state |
| Unexpected alert or visibility timeout | Inspect stdout and traceback against the [element-waiting behavior](../workflows/element-waiting.md) |
| `InvalidSessionIdException` after an 11-minute item pause | The former uninterrupted 660-second sleep exceeded Grid's default 300-second idle timeout. `wait_with_keepalive` now reads the current URL at most 60 sleep seconds apart. Verify the deployed code, check the node's configured `--session-timeout`, and inspect Selenium logs for expiry, browser crashes, or node restarts. See [Grid options](https://www.selenium.dev/documentation/grid/configuration/cli_options/) |
| Long delay after errors | Expect a 180-second sleep after each caught failure, including the third |
| No failure email | Check whether all three attempts failed, `DEBUG` is false, `NAME` and `PASSW_MAIL` are available, and SMTP connection/authentication succeeded |
| Browser remains open after failure | Cleanup is attempted in `finally`; inspect `Failed to close WebDriver session` warnings and remote node health |
| Process exits without a successful transfer | Exhausted attempts followed by successful email do not explicitly set a failure exit status; inspect logs |

- Before rerunning after partial progress, inspect portal state: the [transfer workflow](../workflows/ticket-transfer.md) has no rollback or checkpoint.
- Run `uv run python -m unittest discover -s tests -v` for offline regression checks of login reuse/fallback, cookie/storage persistence, snapshot failures, session inactivity, pause timing, and cleanup. Tests mock browser/portal calls and do not send email or make transfers.
- No scheduler definition is supplied; this runbook documents source behavior rather than a verified deployment schedule.

Related: [runtime architecture](../architecture/runtime.md), [retry and logging](../workflows/retry-and-logging.md), [email notifications](../integrations/email-notifications.md).
