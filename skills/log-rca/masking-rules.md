# Masking and stop rules (single source of truth)

`tests/masking_test.py` parses the JSON block below and applies exactly
these patterns, so the test and the skills cannot drift apart. Edit
patterns here only.

## Stop (credentials): never masked, never quoted

If the selected input matches any `stop` pattern, the skill STOPS. It
does not analyse, summarise, quote, mask or repeat the value. It prints
the stop notice defined in its own `SKILL.md`. Why: masking a credential
still means the credential was pasted into the AI tool, so it must be
treated as exposed and rotated. Placeholders such as `token=[MASKED]`,
`[REDACTED]` or `***` do not trigger a stop.

Stop triggers: token / password / passwd / secret / api key /
authorization assignments with a real value, `Bearer <token>`, and
private-key headers.

## Mask (PII): replaced with `[MASKED]`

If the input has no credential, these patterns are masked before
anything is quoted or output. When any PII was present in the input, the
output starts with:
`Warning: excerpt still contained PII (masked below). Redact locally before sharing next time.`

Masked: labelled bank account (`account=`, `acct=`, `a/c=`), IFSC, PAN,
card number (13-19 digits), Aadhaar (grouped 4-4-4), UPI id / email,
Indian mobile.

```json
{
  "mask": [
    {
      "name": "Bank account, labelled value only (account=/acct=/a/c=)",
      "pattern": "(?i)\\b(account(?:\\s*(?:no\\.?|number))?|acct|a/c)\\s*[:=]\\s*\\d[\\d -]{5,}\\d",
      "replacement": "\\1=[MASKED]"
    },
    {
      "name": "IFSC (4 letters, 0, 6 alphanumeric)",
      "pattern": "\\b[A-Z]{4}0[A-Z0-9]{6}\\b",
      "replacement": "[MASKED]"
    },
    {
      "name": "Indian PAN (5 letters, 4 digits, 1 letter)",
      "pattern": "\\b[A-Z]{5}[0-9]{4}[A-Z]\\b",
      "replacement": "[MASKED]"
    },
    {
      "name": "Card number (13-19 digits, optional space/dash)",
      "pattern": "(?<!\\d)(?:\\d[ -]?){12,18}\\d(?!\\d)",
      "replacement": "[MASKED]"
    },
    {
      "name": "Aadhaar (12 digits grouped 4-4-4, space/dash)",
      "pattern": "(?<!\\d)\\d{4}[ -]\\d{4}[ -]\\d{4}(?!\\d)",
      "replacement": "[MASKED]"
    },
    {
      "name": "UPI id / email address (same pattern covers both)",
      "pattern": "\\b[\\w.\\-]{2,}@[a-zA-Z][a-zA-Z0-9]{1,}\\b",
      "replacement": "[MASKED]"
    },
    {
      "name": "Indian mobile (optional +91, 10 digits starting 6-9)",
      "pattern": "(?<!\\d)(?:\\+91[ -]?)?[6-9]\\d{9}(?!\\d)",
      "replacement": "[MASKED]"
    }
  ],
  "stop": [
    {
      "name": "credential assignment (token/password/secret/api-key/authorization = value)",
      "pattern": "(?i)\\b(token|password|passwd|secret|api[_-]?key|authorization)\\s*[:=]\\s*(?!(?:Bearer\\s+)?(?:\\[[A-Za-z ]+\\]|\\*{3,}))\\S+"
    },
    {
      "name": "Bearer token",
      "pattern": "(?i)\\bBearer\\s+(?!\\[[A-Za-z ]+\\]|\\*{3,})[A-Za-z0-9._~+/=-]{8,}"
    },
    {
      "name": "private key header",
      "pattern": "-----BEGIN [A-Z ]*PRIVATE KEY-----"
    }
  ]
}
```

Limits: pattern-based detection is a safety net, not a guarantee. It does
not catch names, addresses, unlabelled account numbers, ungrouped
Aadhaar numbers, or split / encoded values. Redact locally before
pasting. See `SECURITY.md`.
