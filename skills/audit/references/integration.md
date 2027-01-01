# Integration checklist

How a client (mobile or web) uses an API it does not own. Most production outages caused by a client start here. Check each item against the contract (Postman, OpenAPI, or the project's API docs). Levels are starting points.

## 1. Contract
| Level | Problem | What to check |
|---|---|---|
| P1 | The code disagrees with the contract | Field names, types, required fields, enums, and status codes. The contract wins; report the drift |
| P1 | Units guessed | Money in minor units or decimals, percentages as basis points, time zones, and distance units, each from the contract |
| P1 | Two mappers for one DTO | The same endpoint mapped twice, so one screen shows a different price than another |
| P2 | Undocumented behavior relied on | Default sort, default filters, or default page size the contract does not promise |

## 2. Requests and load
| Level | Problem | What to check |
|---|---|---|
| P1 | Unbounded page loops | Looping over pages to search client-side without a small fixed cap. Filter, sort, and paginate on the server |
| P2 | Fan-out per screen open | Count the requests one screen open makes, multiplied by active users |
| P2 | Fetching hidden UI | Queries for closed sheets, tabs, or off-screen sections |
| P2 | Retries on every error | 4xx retried, 429 retried without `Retry-After`, no backoff |
| P2 | No cancellation | The request's abort signal is passed to the HTTP call; leaving a screen cancels it |
| P2 | Cache keys that never hit | Raw GPS coordinates or timestamps in keys. Round coordinates to about 3 decimals |
| P2 | `staleTime` by accident | Rarely changing data refetched on every mount; fast-changing data cached for long |
| P2 | Refresh storms | Focus or reconnect refetches everything at once |

## 3. Failure and states
| Level | Problem | What to check |
|---|---|---|
| P1 | One failed query blanks the screen | Each section owns its loading, empty, error, stale, and next-page error state |
| P1 | A null field drops the whole list | Mappers skip a bad item instead of throwing; dropped items are logged |
| P2 | Errors with no way out | Retry buttons and readable messages, in the app's language |
| P2 | Sign-in refresh races | Concurrent 401s share one refresh; a failed refresh signs out once |
| P2 | Duplicate writes | POSTs that can repeat carry an idempotency key |
| P3 | Silent partial data | "Showing some results" states when the server reports partial results |

## 4. Claims and content
| Level | Problem | What to check |
|---|---|---|
| P1 | Hardcoded promos, vouchers, expiry dates, or ratings | Anything about money or eligibility comes from the server |
| P1 | A button that only pretends to work | Claim, save, or book actions with no request behind them |
| P1 | Stock or dummy photos shown as real | A neutral local placeholder, never an internet stock photo |
| P2 | Labels the data does not guarantee | "Nearest", "Top rated", "For you" must match the sort or the data |
| P3 | Prices formatted by hand | One shared money formatter |
| P3 | Dates from the device clock decide validity | Expiry, trials, and "today" come from the server or the business's time zone |

## 5. Environment
| Level | Problem | What to check |
|---|---|---|
| P0 | A release build points to the wrong server | Base URLs per build profile; development rewrites never ship |
| P1 | Plain HTTP image or API URLs | HTTPS only in release; blocked cleartext breaks images silently |
| P2 | Missing configuration fails silently | Start-up fails loudly in development when an API URL is missing |
