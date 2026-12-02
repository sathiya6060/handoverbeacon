# Expected outputs for the synthetic examples

Both logs are synthetic. The PAN, card, mobile, UPI and token/password
values planted in them are fake and exist to prove masking: every output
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
