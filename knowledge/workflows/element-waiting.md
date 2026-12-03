---
type: workflow
title: Element Waiting and Alert Recovery
description: The visibility-wait helper retries an element lookup after accepting an unexpected browser alert.
tags: [workflow, selenium, alerts]
generated:
  at: "2026-12-02T21:50:21Z"
---

# Element Waiting and Alert Recovery

Source: [dpmb.py](../../dpmb.py), function `wait_for_element(driver, locator, timeout=30)`.

| Path | Behavior |
| --- | --- |
| Normal | `WebDriverWait(driver, timeout)` waits for `visibility_of_element_located(locator)` and returns the element |
| Unexpected alert | Wait up to 10 seconds for an alert, print its text, accept it, sleep 2 seconds, retry the visibility wait |
| Alert disappears | Catch `NoAlertPresentException`, print `Alert disappeared before handling.`, retry the visibility wait |
| Initial visibility timeout | Print `Timeout waiting for element: {locator}` and re-raise `TimeoutException` |

- Default explicit timeout: 30 seconds; the browser also has a 3-second implicit wait.
- Waiting checks visibility, not clickability; clicking remains the caller's responsibility.
- This helper is used for email and login-button lookup and both ticket controls; password and checkbox lookup use `find_element` directly.
- Alert recovery has no loop for repeated alerts; failures during recovery propagate to the caller.
- The initial timeout handler does not catch exceptions raised from inside an alert-recovery handler.

Related: [portal selectors](../integrations/brnoid-portal.md), [ticket transfer](ticket-transfer.md), [retry and logging](retry-and-logging.md).
