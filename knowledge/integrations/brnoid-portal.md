---
type: integration
title: Brno iD Portal
description: Selenium interacts with the Brno iD ticket page through fixed login and ticket-transfer DOM selectors.
tags: [integration, brnoid, selenium]
generated:
  at: "2026-12-02T21:50:21Z"
---

# Brno iD Portal

Source: [dpmb.py](../../dpmb.py), functions `login` and `get_data`.

- Entry URL: `https://www.brnoid.cz/cs/moje-jizdenky?from=idsjmk`.
- The integration uses browser navigation and clicks; no direct HTTP API client is implemented.

## Login contract

| Order | CSS selector | Action |
| --- | --- | --- |
| 1 | `#email` | Wait for visibility, enter `NAME`, sleep 10 seconds |
| 2 | `#passwd` | Find directly, enter `PASSW`, sleep 10 seconds |
| 3 | `#altcha_checkbox` | Attempt to find and click, then sleep 10 seconds; a bare `except` suppresses errors in this block |
| 4 | `#SubmitLogin` | Wait for visibility, print button text, click, sleep 3 seconds |

`login(driver)` returns the driver without an explicit authenticated-state assertion.

## Ticket controls

| Control | CSS selector |
| --- | --- |
| Transfer (`prenest_loc`) | `#ticket-list > tbody > tr:nth-child(1) > td:nth-child(4) > form > input.anchor` |
| Confirm (`potvrdit_loc`) | `#my-tickets > main > div.customer-tokens > form > input.btn.btn-default.pull-right` |

- The selectors depend on page structure and the first ticket row.
- No ticket ID, destination token, or portal response schema is represented in code.
- These are the selectors used by the repository; current portal compatibility has not been verified.

Related: [ticket-transfer workflow](../workflows/ticket-transfer.md), [element waiting](../workflows/element-waiting.md), [settings](../configuration/settings.md).
