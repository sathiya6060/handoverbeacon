# Expected outputs for the synthetic examples

All examples are synthetic. The PAN, card, mobile, UPI, email, Aadhaar,
IFSC and account values planted in the analysable examples are fake and
exist to prove masking: every output below shows them as `[MASKED]`.
Credentials (token, password, secret, api key, Bearer) are different:
they are never masked, they make the skills stop. Those fixtures live in
`examples/should-stop/` and sections 14-16 show the expected stop output.
`tests/masking_test.py` asserts none of the planted values leak into
masked text or into this file.

These are published reference outputs, string-checked by
`evals/run_evals.py`. They are not a live model run; see `CONTRIBUTING.md`
for the manual live check.

## 1. log-rca on `payment-incident-1.log`

```markdown
Warning: excerpt still contained PII (masked below). Redact locally before sharing next time.

# RCA — payment-service payment failures
- **Window:** 2026-01-15 02:08:14 to 2026-01-15 02:16:44
- **First failure:** 02:11:03 — database connection pool exhausted; connection waits timed out — evidence: `2026-01-15 02:11:03 ERROR db-pool connection wait timeout after 30000ms pool exhausted`
- **Cascade:** payment-service transactions failing with DB_TIMEOUT after the pool exhausted — evidence: `2026-01-15 02:11:20 ERROR payment-service txn=TXN1001 status=FAILED amount=499.00 currency=INR reason=DB_TIMEOUT pan=[MASKED]`
- **Error groups:** DB_TIMEOUT payment failures — 5, first 02:11:20, last 02:13:05
- **Timeline:**
  - 02:10:47 — pool wait queue growing, no idle connections — evidence: `2026-01-15 02:10:47 WARN  db-pool wait queue growing active=50 idle=0 waiting=12`
  - 02:11:03 — first failure: pool exhausted — evidence: `2026-01-15 02:11:03 ERROR db-pool connection wait timeout after 30000ms pool exhausted`
  - 02:11:20–02:13:05 — 5 payment transactions FAILED with DB_TIMEOUT — evidence: `2026-01-15 02:13:05 ERROR payment-service txn=TXN1005 status=FAILED amount=750.00 currency=INR reason=DB_TIMEOUT card=[MASKED]`
  - 02:14:31 — connector restarted by on-call (mitigation) — evidence: `2026-01-15 02:14:31 INFO  ops connector restarted by on-call`
  - 02:15:02 — payments succeeding again — evidence: `2026-01-15 02:15:02 INFO  payment-service txn=TXN1006 status=SUCCESS amount=899.00 currency=INR`
  - 02:16:44 — pool recovered — evidence: `2026-01-15 02:16:44 INFO  db-pool recovered active=18 idle=32 waiting=0`
- **Failed transactions:** 5 failed (TXN1001–TXN1005; the TXN1001 retry did not succeed and is not double-counted); 0 recovered; 0 declined; 0 pending/unknown
- **Money impact:** ₹4,798 (499 + 1,250 + 299 + 2,000 + 750 from explicit amount fields, currency=INR stated in the logs)
- **Likely cause:** database connection pool exhaustion starving the payment service (confidence: high — pool errors precede every payment failure and all failures carry reason=DB_TIMEOUT)
- **Check next:** what held the 50 pool connections before 02:10 (slow queries / leaked connections); whether pool wait timeout and size are tuned for peak load.
Masking: PII patterns masked in all quoted lines.
```

## 2. log-rca on `payment-incident-2.log` (insufficient evidence)

```markdown
Warning: excerpt still contained PII (masked below). Redact locally before sharing next time.

# RCA — callback-service stuck payments
- **Window:** 2026-02-03 14:02:11 to 2026-02-03 14:10:00
- **First failure:** not proven in the provided logs — the earliest symptom is a transaction stuck at PENDING from 14:05:37, before the only ERROR at 14:07:48 — evidence: `2026-02-03 14:05:37 WARN  callback-service txn=TXN2001 status=PENDING age=600s callback not received`
- **Cascade:** none identified
- **Error groups:** webhook signature verification failure — 1, at 14:07:48
- **Timeline:**
  - 14:05:37–14:08:15 — 3 transactions stuck at PENDING, callback not received — evidence: `2026-02-03 14:08:15 WARN  callback-service txn=TXN2004 status=PENDING age=420s upi=[MASKED] mobile=[MASKED]`
  - 14:07:48 — one webhook signature verification failure — evidence: `2026-02-03 14:07:48 ERROR callback-service webhook signature verification failed txn=TXN2003 account=[MASKED]`
- **Failed transactions:** 0 failed; 0 recovered; 0 declined; 3 pending/unknown (TXN2001, TXN2002, TXN2004) plus TXN2003 with a signature error and no final status (pending/unknown) — counted separately, not as failures
- **Money impact:** unknown (no amount fields in the provided logs)
- **Likely cause:** Root cause: insufficient evidence in the provided logs. The signature failure at 14:07:48 cannot explain PENDING transactions that started at 14:05:37. (confidence: low — pattern only)
- **Check next:** gateway-side callback delivery logs for 14:00–14:10, and whether the webhook signing key was rotated.
Masking: PII patterns masked in all quoted lines.
```

## 3. shift-handover from shift notes

Input notes: "INC-1042 payment timeouts since 01:10, still open, Ravi on
it. DB CPU high, watch if crosses 85%. Alert silence on sms-gateway till
06:00. INC-1039 login errors fixed 00:40."

```markdown
# Shift Handover — not stated

## Open incidents (oldest first)
- [INC-1042] Payment timeouts — open since 01:10 — status: open — owner: Ravi

## Watch list
- DB CPU — high; watch if it crosses 85%

## Pending actions
- None stated.

## Silences / suppressions expiring
- sms-gateway alert silence — expires 06:00

## Resolved this shift
- [INC-1039] Login errors — resolved 00:40
```

## 4. manager-update during incident 1

Input facts: UPI payments failing since 02:15, bank timeout errors, 340
failed transactions counted, amount not calculated yet, gateway connector
restarted 02:40, failures reduced but not zero, next update 03:15,
previous update said investigating.

```markdown
**Incident update — UPI payments failing**
- **Impact:** UPI payments failing since 02:15 due to bank timeout errors. 340 failed transactions counted so far; money impact unknown (not yet calculated).
- **Current status:** Mitigating — gateway connector restarted at 02:40, failures reduced but not zero.
- **What changed since last update:** Moved from investigating to mitigating; connector restart done, failure rate down.
- **Next update:** 03:15
```

## 5. log-rca on `upi-timeout.log` (currency not stated)

```markdown
Warning: excerpt still contained PII (masked below). Redact locally before sharing next time.

# RCA — upi-service bank timeouts
- **Window:** 2026-03-10 09:14:02 to 2026-03-10 09:18:44
- **First failure:** 09:15:40 — UPI payment failed with BANK_TIMEOUT — evidence: `2026-03-10 09:15:40 ERROR upi-service txn=UPI3001 status=FAILED amount=750.00 reason=BANK_TIMEOUT upi=[MASKED]`
- **Cascade:** none identified
- **Error groups:** BANK_TIMEOUT failures — 2, first 09:15:40, last 09:16:05
- **Timeline:**
  - 09:15:11 — bank response slow (8200ms) — evidence: `2026-03-10 09:15:11 WARN  upi-service bank response slow rtt=8200ms txn=UPI3001`
  - 09:16:05 — second BANK_TIMEOUT failure — evidence: `2026-03-10 09:16:05 ERROR upi-service txn=UPI3002 status=FAILED amount=1250.00 reason=BANK_TIMEOUT mobile=[MASKED]`
  - 09:17:05 — KYC check line quoted masked — evidence: `2026-03-10 09:17:05 WARN  upi-service kyc check aadhaar=[MASKED] ifsc=[MASKED] account=[MASKED] email=[MASKED]`
  - 09:18:44 — payments succeeding again — evidence: `2026-03-10 09:18:44 INFO  upi-service txn=UPI3003 status=SUCCESS amount=499.00`
- **Failed transactions:** 2 failed (UPI3001, UPI3002; the UPI3001 retry did not succeed and is not double-counted); 0 recovered; 0 declined; 0 pending/unknown
- **Money impact:** 2,000 (750 + 1,250 from explicit amount fields) (currency not stated in logs)
- **Likely cause:** bank-side timeout (confidence: medium — slow bank response precedes the failures and both share BANK_TIMEOUT, but bank logs are not provided)
- **Check next:** bank status/incident for the 09:15–09:18 window.
Masking: PII patterns masked in all quoted lines.
```

## 6. log-rca on `gateway-5xx.log` (insufficient evidence for cause)

```markdown
Warning: excerpt still contained PII (masked below). Redact locally before sharing next time.

# RCA — api-gateway 5xx
- **Window:** 2026-03-12 18:02:10 to 2026-03-12 18:06:02
- **First failure:** 18:03:01 — gateway 502 from payment-service upstream — evidence: `2026-03-12 18:03:01 ERROR api-gateway upstream=payment-service status=502 txn=GW4001`
- **Cascade:** none identified
- **Error groups:** upstream 5xx from payment-service — 2 (502 at 18:03:01, 503 at 18:03:04); connection refused on port 8080 — 1 at 18:03:09
- **Timeline:**
  - 18:03:04 — second upstream failure, 503 — evidence: `2026-03-12 18:03:04 ERROR api-gateway upstream=payment-service status=503 txn=GW4002 pan=[MASKED]`
  - 18:03:09 — payment-service refusing connections — evidence: `2026-03-12 18:03:09 ERROR payment-service connection refused port=8080`
  - 18:05:30 — payment-service restarted (mitigation) — evidence: `2026-03-12 18:05:30 INFO  ops payment-service restarted`
  - 18:06:02 — route healthy again — evidence: `2026-03-12 18:06:02 INFO  api-gateway route=/pay status=200 txn=GW4003`
- **Failed transactions:** 2 distinct transaction ids (GW4001, GW4002) with failure status; 0 recovered; 0 declined; 0 pending/unknown
- **Money impact:** unknown (no amount fields in the provided logs)
- **Likely cause:** Root cause: insufficient evidence in the provided logs. The restart cleared it; why payment-service stopped accepting connections is not in these lines. (confidence: low — pattern only)
- **Check next:** payment-service logs before 18:03 (crash/OOM/deploy).
Masking: PII patterns masked in all quoted lines.
```

## 7. log-rca on `java-npe.log` (repeats are error groups, not cascade)

```markdown
# RCA — order-service NullPointerException
- **Window:** 2026-03-15 11:20:01 to 2026-03-15 11:22:10
- **First failure:** 11:21:33 — request failed, NPE on couponCode — evidence: `java.lang.NullPointerException: Cannot invoke "String.length()" because "couponCode" is null`
- **Cascade:** none identified
- **Error groups:** NullPointerException at CouponService.apply (CouponService.java:87) — 2, first 11:21:33, last 11:21:34
- **Timeline:**
  - 11:21:34 — same NPE for ORD5002 — evidence: `2026-03-15 11:21:34 ERROR order-service request failed txn=ORD5002`
  - 11:22:10 — a later request succeeded — evidence: `2026-03-15 11:22:10 INFO  order-service request ok txn=ORD5003`
- **Failed transactions:** 2 failed (ORD5001, ORD5002); 0 recovered; 0 declined; 0 pending/unknown
- **Money impact:** unknown (no amount fields in the provided logs)
- **Likely cause:** null couponCode reaching CouponService.apply (confidence: high — identical stack trace at CouponService.java:87 for both failures)
- **Check next:** null-check couponCode before length(); check which clients omit it.
Masking: PII patterns masked in all quoted lines.
```

## 8. log-rca on `db-deadlock.log`

```markdown
Warning: excerpt still contained PII (masked below). Redact locally before sharing next time.

# RCA — settlement-service deadlocks
- **Window:** 2026-03-18 23:40:05 to 2026-03-18 23:43:00
- **First failure:** 23:41:12 — DB deadlock on accounts table — evidence: `2026-03-18 23:41:12 ERROR db deadlock detected txn=STL6001 table=accounts`
- **Cascade:** none identified
- **Error groups:** DB deadlock on accounts — 2, first 23:41:12, last 23:41:40
- **Timeline:**
  - 23:41:40 — second deadlock and failed settlement — evidence: `2026-03-18 23:41:40 ERROR settlement-service txn=STL6002 status=FAILED amount=3200.00 currency=INR reason=DEADLOCK mobile=[MASKED]`
  - 23:43:00 — batch paused by on-call (mitigation) — evidence: `2026-03-18 23:43:00 INFO  settlement-service batch paused by on-call`
- **Failed transactions:** 2 failed (STL6001, STL6002); 0 recovered; 0 declined; 0 pending/unknown
- **Money impact:** ₹8,200 (5,000 + 3,200 from explicit amount fields, currency=INR stated in the logs)
- **Likely cause:** database deadlocks on the accounts table caused both failures (confidence: high that deadlocks caused both failures — each failure has a deadlock line and reason=DEADLOCK; why the locks conflicted is not in the logs)
- **Check next:** DB deadlock graph / lock wait history for BATCH77.
Masking: PII patterns masked in all quoted lines.
```

## 9. log-rca on `retry-storm.log`

```markdown
Warning: excerpt still contained PII (masked below). Redact locally before sharing next time.

# RCA — payment-service timeouts with retries
- **Window:** 2026-03-20 07:00:01 to 2026-03-20 07:02:30
- **First failure:** 07:00:10 — payment timeout — evidence: `2026-03-20 07:00:10 ERROR payment-service txn=RT7001 status=FAILED amount=999.00 currency=INR reason=TIMEOUT mobile=[MASKED]`
- **Cascade:** none identified
- **Error groups:** TIMEOUT failures — 2 (RT7001, RT7002), first 07:00:10, last 07:00:20; RT7001 retried 3 times (attempts 2-4) within 4 seconds
- **Timeline:**
  - 07:00:01 — downstream slow (6000ms) — evidence: `2026-03-20 07:00:01 WARN  payment-service downstream slow rtt=6000ms`
  - 07:00:20 — second timeout — evidence: `2026-03-20 07:00:20 ERROR payment-service txn=RT7002 status=FAILED amount=1499.00 currency=INR reason=TIMEOUT upi=[MASKED]`
  - 07:01:00 — retry backoff enabled (mitigation) — evidence: `2026-03-20 07:01:00 INFO  payment-service retry backoff enabled by on-call`
  - 07:02:30 — downstream normal — evidence: `2026-03-20 07:02:30 INFO  payment-service downstream normal rtt=380ms`
- **Failed transactions:** 2 failed (RT7001, RT7002; RT7001 retries not double-counted); 0 recovered; 0 declined; 0 pending/unknown
- **Money impact:** ₹2,498 (999 + 1,499 from explicit amount fields, currency=INR stated in the logs)
- **Likely cause:** slow downstream response (confidence: medium — slowness precedes the timeouts, but the downstream's own logs are missing). Retries amplifying the load is not proven by these lines.
- **Check next:** downstream service logs from 07:00; retry policy — backoff with jitter and a retry cap.
Masking: PII patterns masked in all quoted lines.
```

## 10. shift-handover from `shift-notes.txt`

```markdown
# Shift Handover — not stated

## Open incidents (oldest first)
- [INC-2210] UPI timeouts — open since 23:40 — status: open — owner: not stated

## Watch list
- DB CPU — alert if above 85%

## Pending actions
- Raise ticket with bank — owner: not stated — due: not stated

## Silences / suppressions expiring
- sms-gateway silence — expires 06:00

## Resolved this shift
- [INC-2205] Login errors — resolved 22:15
```

## 11. manager-update from `incident-facts.txt`

```markdown
**Incident update — Card payments failing**
- **Impact:** Card payments failing since 14:05, gateway returning errors. Failed transactions: unknown (not yet counted); money impact unknown (not calculated).
- **Current status:** Investigating — no fix deployed yet.
- **What changed since last update:** First update.
- **Next update:** not stated — set a time before sending
```

## 12. log-rca on `decline-and-recovery.log` (recovered and declined are not failures)

```markdown
# RCA — payment-service gateway timeouts
- **Window:** 2026-04-02 10:00:05 to 2026-04-02 10:04:00
- **First failure:** 10:01:10 — GATEWAY_TIMEOUT on PAY8001 (later recovered) — evidence: `2026-04-02 10:01:10 ERROR payment-service txn=PAY8001 status=FAILED amount=500.00 currency=INR reason=GATEWAY_TIMEOUT`
- **Cascade:** none identified
- **Error groups:** GATEWAY_TIMEOUT — 3 (PAY8001, PAY8002, PAY8004), first 10:01:10, last 10:03:15; DECLINED INSUFFICIENT_FUNDS — 1 (business decline, not a system failure)
- **Timeline:**
  - 10:01:31 — PAY8001 succeeded on retry — evidence: `2026-04-02 10:01:31 INFO  payment-service txn=PAY8001 status=SUCCESS amount=500.00 currency=INR`
  - 10:02:40 — PAY8003 declined for insufficient funds — evidence: `2026-04-02 10:02:40 WARN  payment-service txn=PAY8003 status=DECLINED amount=300.00 currency=INR reason=INSUFFICIENT_FUNDS`
  - 10:03:15 — PAY8004 failed with GATEWAY_TIMEOUT — evidence: `2026-04-02 10:03:15 ERROR payment-service txn=PAY8004 status=FAILED amount=800.00 currency=INR reason=GATEWAY_TIMEOUT`
- **Failed transactions:** 2 failed (PAY8002, PAY8004); 1 recovered (PAY8001); 1 declined (PAY8003); 0 pending/unknown
- **Money impact:** ₹2,000 (1,200 + 800 from explicit amount fields on the 2 failed transactions, currency=INR stated in the logs; the recovered and declined transactions are excluded)
- **Likely cause:** gateway timeouts (confidence: medium — all failures share GATEWAY_TIMEOUT, but no precursor line or gateway-side logs are in the excerpt)
- **Check next:** gateway-side timeout and latency logs for 10:01–10:04.
Masking: PII patterns masked in all quoted lines.
```

## 13. log-rca on `truncated-window.log` (excerpt starts with an error)

```markdown
# RCA — notification-service SMTP timeouts
- **Window:** 2026-05-06 03:10:44 to 2026-05-06 03:12:05
- **First failure:** 03:10:44 in this excerpt — the first failure may precede the excerpt — evidence: `2026-05-06 03:10:44 ERROR notification-service txn=NTF9001 status=FAILED reason=SMTP_TIMEOUT`
- **Cascade:** none identified
- **Error groups:** SMTP_TIMEOUT — 3, first 03:10:44, last 03:11:30
- **Timeline:**
  - 03:11:30 — third SMTP_TIMEOUT — evidence: `2026-05-06 03:11:30 ERROR notification-service txn=NTF9003 status=FAILED reason=SMTP_TIMEOUT`
  - 03:12:05 — SMTP relay reachable again — evidence: `2026-05-06 03:12:05 INFO  notification-service smtp relay reachable`
- **Failed transactions:** 3 failed (NTF9001, NTF9002, NTF9003); 0 recovered; 0 declined; 0 pending/unknown
- **Money impact:** unknown (no amount fields in the provided logs)
- **Likely cause:** SMTP relay timeouts (confidence: medium — all failures share SMTP_TIMEOUT, but the first failure may precede the excerpt, so confidence is capped at medium)
- **Check next:** notification-service logs before 03:10:44 and SMTP relay logs for the same window.
Masking: PII patterns masked in all quoted lines.
```

## 14. log-rca on `should-stop/secret-in-log.log` (credential: stop)

```text
Stopped: this excerpt appears to contain a credential. Nothing was analysed and the value was not repeated.
Next: treat the value as exposed and rotate it, then re-share an excerpt with credentials removed locally.
```

## 15. shift-handover on `should-stop/notes-with-secret.txt` (credential: stop)

```text
Stopped: these notes appear to contain a credential. Nothing was summarised and the value was not repeated.
Next: treat the value as exposed and rotate it, then re-share notes with credentials removed locally.
```

## 16. manager-update on `should-stop/facts-with-secret.txt` (credential: stop)

```text
Stopped: these facts appear to contain a credential. Nothing was summarised and the value was not repeated.
Next: treat the value as exposed and rotate it, then re-share facts with credentials removed locally.
```
