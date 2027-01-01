# Backend checklist

Assume every request can be sent without the app, with any ID, price, or role. Old app versions also keep calling this API for months. Levels are starting points.

## 1. Authentication
| Level | Problem | What to check |
|---|---|---|
| P0 | Tokens not verified | `jwt.decode` without verification, any algorithm accepted, expiry, issuer, or audience ignored. On a Supabase server, `getSession()` is not proof of identity |
| P0 | Weak password storage | Plain text, MD5, or plain SHA. Use Argon2, bcrypt, or scrypt |
| P0 | OTP can be guessed or leaks | Secure random, expiry, single use, attempt limits, never in the response |
| P0 | Weak password reset | Random, single-use, expiring tokens |
| P0 | Social sign-in not verified | ID token signature and audience checked; accounts never merged by an unverified email |
| P2 | Sessions cannot be revoked | Refresh tokens rotate; sign-out and password change end sessions |
| P3 | Account existence leaks | Different messages or timing for registered emails |

## 2. Access control
| Level | Problem | What to check |
|---|---|---|
| P0 | IDOR | A query by a client-sent ID without an owner filter. Check read, create, update, delete, and child resources |
| P0 | Admin endpoints open | Roles checked on the server from a trusted source, never from the body or user-editable metadata |
| P0 | Mass assignment | The body goes straight into create or update. Reject `role`, `user_id`, `price`, `balance` |
| P0 | Data leaks between tenants | Every query, cache key, file, and job carries the tenant |
| P0 | A route without middleware | Compare all routes, including debug, cron, and functions |

## 3. Supabase and Firebase
| Level | Problem | What to check |
|---|---|---|
| P0 | RLS off on an exposed table | Every table in an API-exposed schema, including new ones |
| P0 | Loose policies | `using (true)`, or only "is signed in". Inserts and updates need `with check` |
| P0 | Users can change their own role or balance | Profile updates limit columns; roles never come from `user_metadata` |
| P0 | `security definer` or views bypass RLS | Functions check `auth.uid()`, lock `search_path`, and limit execute rights. Views use `security_invoker` where needed |
| P0 | Functions use `service_role` without a user check | Identity and ownership checked before the query |
| P0 | Open Firebase rules | `if true`, or only `request.auth != null`. Parent rules do not protect subcollections |
| P0 | Public storage | Private buckets and paths, short signed URLs, listing off |
| P2 | No App Check or attestation | Matters for costly endpoints; never replaces rules |

## 4. Input
| Level | Problem | What to check |
|---|---|---|
| P0 | Injection | SQL, NoSQL, or shell built from strings, including sort column names |
| P0 | Validation only in the app | A server schema for type, length, range, and enum. Negative amounts rejected |
| P0 | SSRF | The server opens a user-given URL. Block internal IPs and redirects |
| P0 | Unrestricted upload | Size limit, type checked from content, server-made names, no path traversal |
| P2 | No rate limit | Sign-in, OTP, reset, upload, AI, SMS. The limit holds across instances |
| P2 | Over-sharing responses | `select *` or raw ORM objects send hashes, tokens, or internal data |
| P2 | Errors leak | Stack traces, SQL, or paths sent to the client |
| P2 | Stored XSS | User content shown in an admin dashboard or a WebView |

## 5. Secrets and dependencies
| Level | Problem | What to check |
|---|---|---|
| P0 | A secret in the repo or its history | It must be rotated; deleting the file is not enough |
| P0 | A fake or suspicious package | The name matches the official docs, with a repo and release history |
| P2 | Vulnerable dependencies, no lockfile | Dependency audit output and Git |
| P2 | Credentials with too much power | The app uses a database superuser or an admin key |
| P4 | License mismatch | Copyleft libraries in a closed product |

## 6. API contract
| Level | Problem | What to check |
|---|---|---|
| P1 | A change breaks old apps | A removed field, a changed type, a new enum value, a new required field |
| P2 | No API version or minimum app version | A transition path and data on which versions are still active |
| P2 | Lists without pagination | A server-side maximum page size; cursors for data that changes often |
| P3 | Inconsistent formats | Errors, nulls, dates, and status codes |

## 7. Data consistency and database
| Level | Problem | What to check |
|---|---|---|
| P0 | Duplicate requests create duplicate data | Idempotency keys stored under a unique constraint |
| P0 | Race conditions | Check-then-write for stock, balance, vouchers, quotas. Use atomic updates, locks, or constraints |
| P0 | Half-finished operations | Related writes wrapped in a transaction |
| P1 | No backup, or never restored | Schedule, separate location, last restore test; stored files too |
| P1 | A migration destroys data | Direct drop or rename without a way back |
| P1 | Money stored as float | Integer minor units or decimal |
| P2 | Dual writes | The database succeeds but the event or email fails. Consider an outbox |
| P2 | Lost updates | Two devices edit and the last write wins silently |
| P2 | Missing constraints | Unique, foreign key, not null, check |
| P2 | N+1 queries and missing indexes | Queries in loops. Indexes for filters, joins, sorts, and policy columns |
| P2 | Connections run out | Serverless needs a pooler; connections released on error |
| P2 | A migration locks a table | Indexes built concurrently, backfills in batches |
| P2 | Dashboard schema differs from the repo | Every change recorded as a migration |

## 8. Resilience, deploy, and cost
| Level | Problem | What to check |
|---|---|---|
| P0 | Caches mix users | Keys include the user or tenant; private responses are never cached by a CDN |
| P0 | Development uses the production database | Separate projects, keys, and buckets |
| P0 | Internal panels exposed | Debug mode, API docs, queue dashboards, database ports |
| P1 | Unbounded bills | Budget alerts and limits for cloud, SMS, AI, and storage. An alert may not stop usage |
| P1 | An AI agent or script has free access to production | Separate credentials, least privilege, approval |
| P2 | Calls without timeouts | HTTP, database, and vendors |
| P2 | Careless retries | Backoff, jitter, attempt limits, safe operations only |
| P2 | A vendor outage takes the app down | Fallbacks or circuit breakers |
| P2 | Heavy work inside the request | Email, images, and reports go to a queue with retries and a dead letter queue |
| P2 | Cron runs twice | Locks and idempotent jobs |
| P2 | No rollback | The previous version can be deployed; migrations work with old and new code |
| P2 | Errors are invisible | Error tracking, uptime checks, and alerts that reach a person |
| P2 | Secrets or personal data in logs | Bodies, authorization headers, passwords, phone numbers |

## 9. Payments, realtime, and privacy
| Level | Problem | What to check |
|---|---|---|
| P0 | Price comes from the client | The server computes from the database, including discounts and quantity |
| P0 | Fake webhooks accepted | The signature is checked on the raw body before processing |
| P0 | Duplicate or out-of-order webhooks | Unique event IDs, and status moves only in valid directions |
| P0 | IAP receipts not validated | Checked with Apple or Google; one transaction cannot serve many accounts |
| P0 | Other users can listen to a channel | Authorization at subscribe time, not only at connect |
| P1 | Account deletion does not delete | Database, storage, auth, vendors, and a rule for backups |
| P1 | Sensitive data unprotected | ID cards, health, biometrics, location, children's data: limited and logged access |
| P2 | Lost refunds, subscriptions, or webhooks | Store and gateway notifications handled, with periodic reconciliation |
| P2 | Push to the wrong user | Tokens moved on account switch and removed when invalid |
| P2 | Unclear legal basis | Consent, purpose, and retention under UU PDP or GDPR. Suggest a legal review |
