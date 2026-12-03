---
type: workflow
title: Execution Retries and Logging
description: The script records daily execution logs and retries browser failures up to three times before sending an email notification.
tags: [workflow, retries, logging]
generated:
  at: "2026-12-02T21:50:21Z"
---

# Execution Retries and Logging

Source: [dpmb.py](../../dpmb.py), `__main__` block.

## Attempt policy

| Condition | Behavior |
| --- | --- |
| `DEBUG=False` | Up to three calls to `get_data(HEADLESS, DEBUG)` |
| Normal return | Print and log `finished normally`, set `finished_ok=True`, stop retrying |
| Caught `Exception` | Print and log a full formatted traceback, sleep 180 seconds |
| All attempts fail | After the third failure's sleep, call `send_mail('salinkarta issue...', None)` |
| `DEBUG=True` | Single call without the surrounding retry loop or terminal failure email |

- Every caught browser failure sleeps, including the final one; three failures incur 540 seconds of explicit retry sleeps plus execution time.
- Retrying repeats all browser actions; successful earlier clicks are not tracked or reversed.
- Email delivery has no retry here, and a mail exception propagates.
- If all browser attempts fail but email succeeds, the script does not explicitly raise or set a nonzero exit status.

## Log contract

| Property | Value |
| --- | --- |
| Directory | `./logs`, created if absent |
| Filename | `logs/dpmbYYYY-MM-DD.log`, using `date.today()` at startup |
| Encoding / mode | UTF-8 / append |
| Root logger level | `INFO` |
| Format | `%(asctime)s - %(levelname)s - %(message)s` |
| Explicit info events | `program started`, `webdriver ok`, `finished normally` |
| Explicit error event | `Exception occured: ` followed by the traceback |

- No timezone override or log rotation/retention policy is configured.
- Login progress, round completion, and helper diagnostics are printed; they are not directly passed to the logger.
- `finished normally` indicates a normal function return, with the [ticket-outcome limitations](ticket-transfer.md) described separately.

Related: [email notifications](../integrations/email-notifications.md), [settings](../configuration/settings.md), [operations](../runbooks/operation.md).
