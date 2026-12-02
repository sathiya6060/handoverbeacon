# Masking rules (single source of truth)

Every handoverbeacon skill masks these patterns as `[MASKED]` before
quoting or outputting anything. `tests/masking_test.py` parses the JSON
block below and applies exactly these patterns, so the test and the
skills cannot drift apart. Edit patterns here only.

| Pattern | Regex | Replacement |
|---|---|---|
| token/password/secret/api-key/authorization value | `(?i)\b(token\|password\|passwd\|secret\|api[_-]?key\|authorization)\s*[:=]\s*(?:Bearer\s+)?\S+` | `\1=[MASKED]` |
| Bearer token | `(?i)\bBearer\s+\S+` | `Bearer [MASKED]` |
| Bank account, labelled value only (`account=`/`acct=`/`a/c=`) | `(?i)\b(account(?:\s*(?:no\.?\|number))?\|acct\|a/c)\s*[:=]\s*\d[\d -]{5,}\d` | `\1=[MASKED]` |
| IFSC (4 letters, 0, 6 alphanumeric) | `\b[A-Z]{4}0[A-Z0-9]{6}\b` | `[MASKED]` |
| Indian PAN (5 letters, 4 digits, 1 letter) | `\b[A-Z]{5}[0-9]{4}[A-Z]\b` | `[MASKED]` |
| Card number (13-19 digits, optional space/dash) | `(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)` | `[MASKED]` |
| Aadhaar (12 digits grouped 4-4-4, space/dash) | `(?<!\d)\d{4}[ -]\d{4}[ -]\d{4}(?!\d)` | `[MASKED]` |
| UPI id / email address (same pattern covers both) | `\b[\w.\-]{2,}@[a-zA-Z][a-zA-Z0-9]{1,}\b` | `[MASKED]` |
| Indian mobile (optional +91, 10 digits starting 6-9) | `(?<!\d)(?:\+91[ -]?)?[6-9]\d{9}(?!\d)` | `[MASKED]` |

```json
[
  {
    "name": "token/password/secret/api-key/authorization value",
    "pattern": "(?i)\\b(token|password|passwd|secret|api[_-]?key|authorization)\\s*[:=]\\s*(?:Bearer\\s+)?\\S+",
    "replacement": "\\1=[MASKED]"
  },
  {
    "name": "Bearer token",
    "pattern": "(?i)\\bBearer\\s+\\S+",
    "replacement": "Bearer [MASKED]"
  },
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
]
```

Limits: pattern-based masking is a safety net, not a guarantee. It does
not catch names, addresses, unlabelled account numbers, ungrouped
Aadhaar numbers, or split / encoded values. Review output before
sharing. See `SECURITY.md`.
