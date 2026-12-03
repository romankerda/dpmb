---
type: integration
title: Email Notifications
description: The mail helper sends an HTML message through Gmail SMTP to the same address used as the sender.
tags: [integration, email, smtp]
generated:
  at: "2026-12-02T21:50:21Z"
---

# Email Notifications

Source: [mail.py](../../mail.py), function `send_mail(body, file_paths)`; caller: [dpmb.py](../../dpmb.py).

| Setting | Implemented value |
| --- | --- |
| Server | `smtp.gmail.com`, port `587` |
| Transport sequence | Connect, `starttls()`, login, `sendmail()`, `quit()` |
| Sender and recipient | Both read from `NAME` |
| Authentication password | `PASSW_MAIL` |
| Subject | `Esketit` |
| Terminal automation failure | Body `salinkarta issue...`, `file_paths=None` |

## Message contract

- Outer container: `multipart/related`; nested container: `multipart/alternative`.
- `body` is interpolated directly into HTML; no escaping or plain-text alternative is implemented.
- When `file_paths` is not `None`, each path is read in binary mode into a `MIMEImage`.
- Images receive content IDs `image0`, `image1`, etc., and matching HTML `cid:` references.
- The current automation caller supplies no images.
- The helper returns no delivery result and has no exception handling, retry loop, or `finally` cleanup.
- Its call after exhausted browser attempts is outside the browser retry handler, so mail failures propagate.

Related: [retry and logging workflow](../workflows/retry-and-logging.md), [settings](../configuration/settings.md), [operations](../runbooks/operation.md).
