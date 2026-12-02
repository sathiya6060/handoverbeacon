# Expected outputs for the synthetic examples

All examples are synthetic. The PAN, card, mobile, UPI, email,
Aadhaar, IFSC, account and token/password values planted in them are fake and exist to prove masking: every output
below shows them as `[MASKED]`. `tests/masking_test.py` asserts none of
the planted values leak into masked text or into this file.

## 1. log-rca on `payment-incident-1.log`

```markdown
# RCA — payment-service payment failures
- **Window:** 2026-01-15 02:08:14 to 2026-01-15 02:16:44
- **First failure:** 02:11:03 — database connection pool exhausted; connection waits timed out — evidence: `2026-01-15 02:11:03 ERROR db-pool connection wait timeout after 30000ms pool exhausted`
- **Cascade:** payment transactions failing with DB_TIMEOUT after the pool exhausted — evidence: `2026-01-15 02:11:20 ERROR payment-service txn=TXN1001 status=FAILED amount=499.00 reason=DB_TIMEOUT pan=[MASKED]`
- **Timeline:**
  - 02:10:47 — pool wait queue growing, no idle connections — evidence: `2026-01-15 02:10:47 WARN db-pool wait queue growing active=50 idle=0 waiting=12`
  - 02:11:03 — first failure: pool exhausted — evidence: `2026-01-15 02:11:03 ERROR db-pool connection wait timeout after 30000ms pool exhausted`
  - 02:11:20–02:13:05 — 5 payment transactions FAILED with DB_TIMEOUT — evidence: `2026-01-15 02:13:05 ERROR payment-service txn=TXN1005 status=FAILED amount=750.00 reason=DB_TIMEOUT card=[MASKED]`
  - 02:14:31 — connector restarted by on-call (mitigation) — evidence: `2026-01-15 02:14:31 INFO ops connector restarted by on-call`
  - 02:15:02 — payments succeeding again — evidence: `2026-01-15 02:15:02 INFO payment-service txn=TXN1006 status=SUCCESS amount=899.00`
  - 02:16:44 — pool recovered — evidence: `2026-01-15 02:16:44 INFO db-pool recovered active=18 idle=32 waiting=0`
- **Failed transactions:** 5 distinct transaction ids (TXN1001–TXN1005; the TXN1001 retry is not double-counted)
- **Money impact:** ₹4,798 (499 + 1,250 + 299 + 2,000 + 750, from explicit amount fields on the 5 failed transactions)
- **Likely cause:** database connection pool exhaustion starving the payment service (confidence: high — pool errors precede every payment failure, and all failures carry reason=DB_TIMEOUT)
- **Check next:** what held the 50 pool connections before 02:10 (slow queries / leaked connections); whether pool wait timeout and size are tuned for peak load.
Masking: PII patterns masked in all quoted lines.
```

## 2. log-rca on `payment-incident-2.log` (insufficient evidence)

```markdown
# RCA — callback-service stuck payments
- **Window:** 2026-02-03 14:02:11 to 2026-02-03 14:10:00
- **First failure:** not proven in the provided logs — the earliest symptom is transactions stuck at PENDING from 14:05:37, before the only ERROR at 14:07:48 — evidence: `2026-02-03 14:05:37 WARN callback-service txn=TXN2001 status=PENDING age=600s callback not received`
- **Cascade:** cannot be separated without a proven first failure.
- **Timeline:**
  - 14:05:37–14:08:15 — 3 transactions stuck at PENDING, callback not received — evidence: `2026-02-03 14:08:15 WARN callback-service txn=TXN2004 status=PENDING age=420s upi=[MASKED] mobile=[MASKED]`
  - 14:07:48 — one webhook signature verification failure — evidence: `2026-02-03 14:07:48 ERROR callback-service webhook signature verification failed txn=TXN2003 password=[MASKED]`
- **Failed transactions:** 0 FAILED; 3 stuck at PENDING (TXN2001, TXN2002, TXN2004) — counted separately, not as failures
- **Money impact:** unknown (no amount fields in the provided logs)
- **Likely cause:** Root cause: insufficient evidence in the provided logs. The signature failure at 14:07:48 cannot explain PENDING transactions that started at 14:05:37.
- **Check next:** gateway-side callback delivery logs for 14:00–14:10, and whether the webhook signing secret was rotated.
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

## 5. log-rca on `upi-timeout.log`

```markdown
# RCA — upi-service bank timeouts
- **Window:** 2026-03-10 09:14:02 to 09:18:44
- **First failure:** 09:15:40 — UPI payment failed with BANK_TIMEOUT — evidence: `2026-03-10 09:15:40 ERROR upi-service txn=UPI3001 status=FAILED amount=750.00 reason=BANK_TIMEOUT upi=[MASKED]`
- **Cascade:** second timeout failure at 09:16:05 — evidence: `2026-03-10 09:16:05 ERROR upi-service txn=UPI3002 status=FAILED amount=1250.00 reason=BANK_TIMEOUT mobile=[MASKED]`
- **Timeline:**
  - 09:15:11 — bank response slow (8200ms) — evidence: `2026-03-10 09:15:11 WARN  upi-service bank response slow rtt=8200ms txn=UPI3001`
  - 09:17:05 — KYC check line quoted masked — evidence: `2026-03-10 09:17:05 WARN  upi-service kyc check aadhaar=[MASKED] ifsc=[MASKED] account=[MASKED] email=[MASKED]`
  - 09:18:44 — payments succeeding again — evidence: `2026-03-10 09:18:44 INFO  upi-service txn=UPI3003 status=SUCCESS amount=499.00`
- **Failed transactions:** 2 distinct transaction ids (UPI3001 retry not double-counted)
- **Money impact:** ₹2,000 (750 + 1,250, from explicit amount fields)
- **Likely cause:** bank-side timeout (confidence: medium — timeouts precede failures, bank logs not provided)
- **Check next:** bank status/incident for 09:15–09:18 window.
Masking: PII patterns masked in all quoted lines.
```

## 6. log-rca on `gateway-5xx.log` (insufficient evidence for cause)

```markdown
# RCA — api-gateway 5xx
- **Window:** 2026-03-12 18:02:10 to 18:06:02
- **First failure:** 18:03:01 — gateway 502 from payment-service upstream — evidence: `2026-03-12 18:03:01 ERROR api-gateway upstream=payment-service status=502 txn=GW4001`
- **Cascade:** 503 at 18:03:04 and connection refused at 18:03:09 — evidence: `2026-03-12 18:03:04 ERROR api-gateway upstream=payment-service status=503 txn=GW4002 pan=[MASKED]`
- **Timeline:**
  - 18:05:30 — payment-service restarted (mitigation) — evidence: `2026-03-12 18:05:30 INFO  ops payment-service restarted`
  - 18:06:02 — route healthy again — evidence: `2026-03-12 18:06:02 INFO  api-gateway route=/pay status=200 txn=GW4003`
- **Failed transactions:** 2 gateway failure lines (GW4001, GW4002)
- **Money impact:** unknown (no amount fields in the provided logs)
- **Likely cause:** Root cause: insufficient evidence in the provided logs. Restart cleared it; why payment-service stopped accepting connections is not in these lines.
- **Check next:** payment-service logs before 18:03 (crash/OOM/deploy).
Masking: PII patterns masked in all quoted lines.
```

## 7. log-rca on `java-npe.log`

```markdown
# RCA — order-service NullPointerException
- **Window:** 2026-03-15 11:20:01 to 11:22:10
- **First failure:** 11:21:33 — request failed, NPE on couponCode — evidence: `java.lang.NullPointerException: Cannot invoke "String.length()" because "couponCode" is null`
- **Cascade:** same NPE at 11:21:34 for ORD5002 — evidence: `2026-03-15 11:21:34 ERROR order-service request failed txn=ORD5002`
- **Timeline:**
  - 11:22:10 — request without the failing path succeeded — evidence: `2026-03-15 11:22:10 INFO  order-service request ok txn=ORD5003`
- **Failed transactions:** 2 distinct transaction ids (ORD5001, ORD5002)
- **Money impact:** unknown (no amount fields in the provided logs)
- **Likely cause:** null couponCode reaching CouponService.apply (confidence: high — identical stack trace, CouponService.java:87)
- **Check next:** null-check couponCode before length(); check which clients omit it.
Masking: PII patterns masked in all quoted lines.
```

## 8. log-rca on `db-deadlock.log`

```markdown
# RCA — settlement-service deadlocks
- **Window:** 2026-03-18 23:40:05 to 23:43:00
- **First failure:** 23:41:12 — DB deadlock on accounts table — evidence: `2026-03-18 23:41:12 ERROR db deadlock detected txn=STL6001 table=accounts`
- **Cascade:** second deadlock at 23:41:40 — evidence: `2026-03-18 23:41:40 ERROR settlement-service txn=STL6002 status=FAILED amount=3200.00 reason=DEADLOCK token=[MASKED]`
- **Timeline:**
  - 23:43:00 — batch paused by on-call (mitigation) — evidence: `2026-03-18 23:43:00 INFO  settlement-service batch paused by on-call`
- **Failed transactions:** 2 distinct transaction ids (STL6001, STL6002)
- **Money impact:** ₹8,200 (5,000 + 3,200, from explicit amount fields)
- **Likely cause:** lock-ordering deadlock in settlement batch (confidence: medium — repeated deadlocks on same table; lock graph not in logs)
- **Check next:** DB deadlock graph / lock wait history for BATCH77.
Masking: PII patterns masked in all quoted lines.
```

## 9. log-rca on `retry-storm.log`

```markdown
# RCA — payment-service retry storm
- **Window:** 2026-03-20 07:00:01 to 07:02:30
- **First failure:** 07:00:10 — payment timeout — evidence: `2026-03-20 07:00:10 ERROR payment-service txn=RT7001 status=FAILED amount=999.00 reason=TIMEOUT mobile=[MASKED]`
- **Cascade:** 3 retries of RT7001 within 6 seconds, then RT7002 timeout — evidence: `2026-03-20 07:00:20 ERROR payment-service txn=RT7002 status=FAILED amount=1499.00 reason=TIMEOUT upi=[MASKED]`
- **Timeline:**
  - 07:01:00 — retry backoff enabled (mitigation) — evidence: `2026-03-20 07:01:00 INFO  payment-service retry backoff enabled by on-call`
  - 07:02:30 — downstream normal — evidence: `2026-03-20 07:02:30 INFO  payment-service downstream normal rtt=380ms`
- **Failed transactions:** 2 distinct transaction ids (RT7001 retries not double-counted)
- **Money impact:** ₹2,498 (999 + 1,499, from explicit amount fields)
- **Likely cause:** downstream slowness amplified by immediate retries (confidence: medium)
- **Check next:** retry policy — backoff with jitter and a retry cap.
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
