# Web checklist

Anything sent to the browser is public: bundles, source maps, and server-rendered data. Levels are starting points. Also apply `integration.md` for API calls, and `backend.md` for server routes, API handlers, and server actions in the same repo.

## 1. Secrets and exposure
| Level | Problem | What to check |
|---|---|---|
| P0 | A secret key ships to the browser | `NEXT_PUBLIC_`, `VITE_`, `REACT_APP_`, and `NUXT_PUBLIC_` values are bundled. Server-only keys never get those prefixes |
| P0 | Server data leaks into the page | Props, loaders, or server components that pass whole records, tokens, or internal fields to the client |
| P2 | Source maps published | Production source maps expose the code; upload them to error tracking instead |
| P2 | Staging is public and indexed | Staging behind auth, with `noindex` |

## 2. Auth and sessions
| Level | Problem | What to check |
|---|---|---|
| P1 | Tokens in `localStorage` | Readable by any script on the page. Prefer `HttpOnly`, `Secure`, `SameSite` cookies |
| P1 | Cookies without flags | `HttpOnly`, `Secure`, and `SameSite` on session cookies |
| P1 | CSRF on cookie sessions | State-changing requests need `SameSite` plus a CSRF token or origin check |
| P1 | Protection only in the UI | Hidden pages or buttons without a server check; middleware that skips API routes |
| P2 | Sign-out leaves data | Caches, stores, and service worker caches cleared |

## 3. Browser attacks
| Level | Problem | What to check |
|---|---|---|
| P1 | XSS | `dangerouslySetInnerHTML`, `v-html`, `innerHTML`, or unsanitized Markdown from users or AI |
| P2 | Open redirect | A redirect target taken from a URL parameter without an allowlist |
| P2 | No security headers | Content-Security-Policy, `frame-ancestors` or X-Frame-Options, HSTS |
| P2 | CORS with credentials | `Access-Control-Allow-Origin` echoing any origin while cookies are allowed |
| P3 | Third-party scripts unpinned | Scripts from CDNs without integrity hashes, or tag managers with broad access |

## 4. State, errors, and forms
| Level | Problem | What to check |
|---|---|---|
| P2 | One error blanks the page | Error boundaries per route or section |
| P2 | Double submit | Submit buttons lock while the request runs; the server is idempotent |
| P2 | Stale data after deploy | Service workers and caches update; old chunks fail gracefully |
| P2 | Private pages cached by a CDN | `Cache-Control: private` or `no-store` on personalized responses |
| P3 | Lost form input | Unsaved changes warn before leaving |

## 5. Performance, accessibility, and privacy
| Level | Problem | What to check |
|---|---|---|
| P2 | Slow first load | Large bundles, unoptimized images, render-blocking scripts, no code splitting |
| P2 | Long lists rendered at once | Virtualization or pagination |
| P3 | Accessibility gaps | Keyboard access, focus order, labels, contrast, alt text |
| P2 | Tracking before consent | Analytics and ads start only after consent where the law requires it |
| P2 | Errors are invisible | Error tracking in production with source maps uploaded privately |
