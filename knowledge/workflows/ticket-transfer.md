---
type: workflow
title: Ticket Transfer
description: Each automation attempt logs into the ticket portal and performs two transfer-and-confirm rounds against the first ticket row.
tags: [workflow, tickets, selenium]
generated:
  at: "2026-12-02T21:50:21Z"
---

# Ticket Transfer

Source: [dpmb.py](../../dpmb.py), function `get_data(headless, debug)`.

1. Build Chrome options and create either a local or remote WebDriver according to `debug`.
2. Maximize the browser, print and log `webdriver ok`, and set the implicit wait to 3 seconds.
3. Open the ticket URL and call `login(driver)` using the [portal contract](../integrations/brnoid-portal.md).
4. Repeat exactly twice:
   - Wait for the first row's transfer control and click it.
   - Wait for the confirmation control and click it.
   - Print `round finished`.
5. Call `driver.quit()` after both rounds complete.

## Outcome boundaries

- Each round locates `tr:nth-child(1)` again; code does not iterate two distinct ticket IDs.
- No explicit destination selection, final-state check, or ticket data extraction is implemented.
- A normal return means the browser sequence and `quit()` completed without an exception; it does not assert a business outcome.
- `driver.quit()` is not in a `finally` block, so earlier failures can leave a session open.
- A retry starts the complete sequence in a new browser session; there is no checkpoint or rollback of earlier clicks.

Related: [runtime](../architecture/runtime.md), [element waiting](element-waiting.md), [retry and logging](retry-and-logging.md).
