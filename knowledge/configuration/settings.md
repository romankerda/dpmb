---
type: configuration
title: Environment Variables and Runtime Switches
description: Environment variables supply credentials, the remote driver endpoint, and an optional browser-session file while source constants select execution modes.
tags: [configuration, credentials, webdriver]
generated:
  at: "2026-12-05T08:59:52Z"
---

# Environment Variables and Runtime Switches

Sources: [dpmb.py](../../dpmb.py), [browser_session.py](../../browser_session.py), [mail.py](../../mail.py), [start.sh](../../start.sh).

| Variable | Consumer | Meaning |
| --- | --- | --- |
| `NAME` | `login`, `send_mail` | Portal email input; also both email sender and recipient |
| `PASSW` | `login` | Portal password |
| `HOST` | `get_data` when `debug=False` | Selenium Remote WebDriver command executor URL |
| `SESSION_FILE` | `browser_session` | Optional snapshot path on the Python host; defaults to `.state/brnoid-session.json` beside the script. `~` is expanded; relative overrides use the working directory |
| `PASSW_MAIL` | `send_mail` | SMTP authentication password |
| `OMP_NUM_THREADS` | Shell launcher | Exported as `3` by `start.sh` |

- `load_dotenv()` runs before logging and browser startup in the script entry point.
- Helpers read variables with `os.getenv` or `os.environ.get`; no explicit required-variable validation exists.
- Importing the modules alone does not load dotenv.
- Credential values are intentionally omitted from this documentation.
- Preserve the [browser session file](../workflows/browser-session.md) across runs or container replacements to retain login. Saved state is matched against `NAME`; credentials are still needed when the portal requires a new login.

| Source constant | Default | Effect |
| --- | --- | --- |
| `DEBUG` | `False` | Remote browser with up to three attempts; `True` uses local Chrome with a single uncaught call |
| `HEADLESS` | `False` | `True` adds Chrome's `--headless=new` option |

- These switches are source assignments, not command-line arguments or environment settings.
- Browser options always include `--disable-search-engine-choice-screen` and `--disable-notifications`.
- The portal URL, CSS selectors, retry delays, and SMTP endpoint are hardcoded in their respective modules.

Related: [runtime](../architecture/runtime.md), [portal integration](../integrations/brnoid-portal.md), [email notifications](../integrations/email-notifications.md), [operations](../runbooks/operation.md).
