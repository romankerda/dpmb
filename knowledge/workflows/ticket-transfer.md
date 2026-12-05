---
type: workflow
title: Ticket Transfer
description: Each automation attempt selects each destination label for two transfers of the first ticket, keeping the browser session active during item pauses.
tags: [workflow, tickets, selenium]
generated:
  at: "2026-12-05T08:59:52Z"
---

# Ticket Transfer

Source: [dpmb.py](../../dpmb.py), function `get_data(headless, debug)`.

1. Build Chrome options and create either a local or remote WebDriver according to `debug`.
2. Maximize the browser, print and log `webdriver ok`, and set the implicit wait to 3 seconds.
3. Call `ensure_logged_in(driver)` to open the ticket URL, reuse authenticated state or log in as needed, and save a local snapshot using [browser session reuse](browser-session.md).
4. Open the first ticket row's transfer control, find the `customer-tokens` form, and count its `label` elements.
5. For each label index, repeat exactly twice: re-find the form and labels, click that label, sleep 1 second, click confirmation, sleep 3 seconds, reopen the first ticket's transfer control, and sleep 3 seconds.
6. Re-find the form's `em` elements and print and log `round finished for item: {items[i].text}`.
7. Pause for 660 seconds after every item, including the last, using `wait_with_keepalive(driver, 660)`. The helper sleeps in chunks of at most 60 seconds and reads `driver.current_url` after each chunk. These read-only WebDriver commands keep the Grid session active without navigating or clicking the portal. A monotonic deadline accounts for command time when calculating the next sleep.
8. Attempt `driver.quit()` in a `finally` block after success or any failure following driver creation. Cleanup exceptions are logged as warnings and suppressed so that the original failure can reach the retry loop.

## Outcome boundaries

- Each round locates `tr:nth-child(1)` again; code does not iterate two distinct ticket IDs.
- Destinations are selected by label index; there is no final-state check or ticket data extraction.
- A normal return means the browser sequence completed; it does not assert a business outcome or successful cleanup.
- Keepalive failures propagate to the existing attempt retry policy. Keepalives prevent normal Grid inactivity expiry (default 300 seconds), but do not recover a crashed browser, restarted Grid node, or expired portal login. See [Selenium Grid session timeout](https://www.selenium.dev/documentation/grid/configuration/cli_options/).
- A retry starts the complete sequence in a new browser session; there is no checkpoint or rollback of earlier clicks.

Related: [runtime](../architecture/runtime.md), [element waiting](element-waiting.md), [retry and logging](retry-and-logging.md).
