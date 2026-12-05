---
type: architecture
title: Automation Runtime
description: The repository runs a synchronous Selenium ticket-transfer script with a separate SMTP notification helper.
tags: [architecture, selenium, runtime]
generated:
  at: "2026-12-05T08:59:52Z"
---

# Automation Runtime

| Source | Responsibility |
| --- | --- |
| [dpmb.py](../../dpmb.py) | Login, browser actions, element waiting, execution retries, and log setup |
| [browser_session.py](../../browser_session.py) | Load and save local Brno iD cookies and browser storage for local or remote Chrome |
| [mail.py](../../mail.py) | `send_mail(body, file_paths)` builds and sends HTML email with optional inline images |
| [start.sh](../../start.sh) | Sets `OMP_NUM_THREADS=3`, changes to `/app/dpmb`, runs `uv run python dpmb.py` |
| [hello.py](../../hello.py) | Standalone greeting entry point; no automation calls |
| [pyproject.toml](../../pyproject.toml) | Project `dpmb` version `0.1.0`, Python `>=3.12`, direct dependencies |
| [.python-version](../../.python-version) | Selects Python `3.12` |
| [uv.lock](../../uv.lock) | Dependency lock; includes `python-dotenv` `1.2.2` and `selenium` `4.46.0` |

## Execution boundaries

- Direct dependencies: `python-dotenv>=1.2.2` and `selenium>=4.46.0`; email uses Python's standard library.
- `dpmb.py` loads dotenv and configures logging only inside its `__main__` block.
- Default execution uses remote Chrome through `HOST`; debug mode uses local Chrome.
- Both modes use [browser session reuse](../workflows/browser-session.md) to restore portal authentication as needed and save authenticated state on the script host.
- `get_data(headless, debug)` performs browser actions and returns no domain data.
- No database, persistent ticket model, web server, or scheduler configuration is implemented in the source files.

Related: [settings](../configuration/settings.md), [ticket transfer](../workflows/ticket-transfer.md), [operations](../runbooks/operation.md).
