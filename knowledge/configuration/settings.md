---
type: configuration
title: Environment Variables and Runtime Switches
description: Environment variables supply portal and mail credentials and the remote driver endpoint while source constants select execution modes.
tags: [configuration, credentials, webdriver]
generated:
  at: "2026-12-02T21:50:21Z"
---

# Environment Variables and Runtime Switches

Sources: [dpmb.py](../../dpmb.py), [mail.py](../../mail.py), [start.sh](../../start.sh).

| Variable | Consumer | Meaning |
| --- | --- | --- |
| `NAME` | `login`, `send_mail` | Portal email input; also both email sender and recipient |
| `PASSW` | `login` | Portal password |
| `HOST` | `get_data` when `debug=False` | Selenium Remote WebDriver command executor URL |
| `PASSW_MAIL` | `send_mail` | SMTP authentication password |
| `OMP_NUM_THREADS` | Shell launcher | Exported as `3` by `start.sh` |

- `load_dotenv()` runs before logging and browser startup in the script entry point.
- Helpers read variables with `os.getenv` or `os.environ.get`; no explicit required-variable validation exists.
- Importing the modules alone does not load dotenv.
- Credential values are intentionally omitted from this documentation.

| Source constant | Default | Effect |
| --- | --- | --- |
| `DEBUG` | `False` | Remote browser with up to three attempts; `True` uses local Chrome with a single uncaught call |
| `HEADLESS` | `False` | `True` adds Chrome's `--headless=new` option |

- These switches are source assignments, not command-line arguments or environment settings.
- Browser options always include `--disable-search-engine-choice-screen` and `--disable-notifications`.
- The portal URL, CSS selectors, retry delays, and SMTP endpoint are hardcoded in their respective modules.

Related: [runtime](../architecture/runtime.md), [portal integration](../integrations/brnoid-portal.md), [email notifications](../integrations/email-notifications.md), [operations](../runbooks/operation.md).
