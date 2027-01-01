# Mobile checklist

Everything on the user's phone can be read and changed by the user. Client-side protection is convenience; real protection lives on the server. Levels are starting points. Also apply `integration.md` when the app calls an API.

## 1. Secrets
| Level | Problem | What to check |
|---|---|---|
| P0 | A secret key ships in the app | Payment secret keys, AI keys, `service_role`, cloud credentials. `EXPO_PUBLIC_`, `--dart-define`, `BuildConfig`, and `react-native-config` values are bundled |
| P0 | A secret is in Git history | `.env`, keystores, `.p8`, `.p12`, or service accounts ever committed |
| P2 | A public key has no restriction | Google Maps or Firebase keys limited to the package or bundle ID and to the APIs used (check the dashboard) |

## 2. Storage and session
| Level | Problem | What to check |
|---|---|---|
| P1 | Tokens stored unencrypted | AsyncStorage, SharedPreferences, UserDefaults, or MMKV without a key. Use Keychain or Keystore (`expo-secure-store`, `flutter_secure_storage`), including for auth SDKs |
| P1 | The previous user's data shows for the next account | Sign-out clears tokens, the query cache, stores, the local database, and the push token |
| P2 | Refresh races | Several 401s at once trigger one refresh, and a failed refresh does not loop |
| P2 | A network error signs the user out | Only a rejection from the server clears the session |
| P2 | Biometrics only hide the UI | The biometric result unlocks a Keychain or Keystore item, not a boolean |
| P2 | Sensitive data leaks on the device | Clipboard, app switcher snapshot, cache, backups, temp files |

## 3. Network
| Level | Problem | What to check |
|---|---|---|
| P1 | TLS off or plain HTTP in release | `usesCleartextTraffic`, `NSAllowsArbitraryLoads`, `badCertificateCallback`, empty trust managers. Exceptions only in debug builds |
| P2 | No timeout or cancellation | Requests time out and cancel when the screen closes |
| P2 | Retries create duplicates | A POST retried without an idempotency key |
| P4 | Pinning without a plan | If pinning is used: a backup pin and a rotation plan |

## 4. Entry points from outside
| Level | Problem | What to check |
|---|---|---|
| P1 | A deep link carries a token or acts at once | Custom schemes can be claimed by other apps. Use Universal or App Links, PKCE for OAuth, and confirmation for important actions |
| P1 | A WebView loads any page | URLs on an allowlist. Bridges (`onMessage`, `addJavascriptInterface`) check origin and content |
| P2 | Exported Android components | Exported activities, services, receivers, and providers validate their intents |
| P2 | Push payloads are trusted | Push data never decides permissions |

## 5. State, lifecycle, and offline
| Level | Problem | What to check |
|---|---|---|
| P2 | Double taps | Submit buttons lock while the request runs |
| P2 | An old response overwrites a newer one | Fast search or tab switches cancel or ignore stale requests |
| P2 | Updates after the screen closed | State set after `await` without a mounted check, or effects without cleanup |
| P2 | One error crashes the app | An error boundary or global handler, per route |
| P2 | Offline is a dead end | A message and recovery when the connection returns, including Wi-Fi without internet |
| P2 | Optimistic updates without rollback | The UI returns to the truth when the server rejects |
| P2 | A local database without migrations | Updating from an old version neither crashes nor wipes data |
| P2 | Permission denied is a dead end | Denied, permanently denied, and partial grants (selected photos, approximate location) |
| P2 | Push is unreliable | New tokens reach the server, are removed at sign-out, and a tap opens the right screen |
| P3 | A form is lost after the OS kills the app | Important state is restored |

## 6. Performance and compatibility
| Level | Problem | What to check |
|---|---|---|
| P2 | Long lists rendered at once | `ScrollView` with `map`, or `ListView(children:)`. Use FlatList, FlashList, or `ListView.builder` with pagination |
| P2 | Heavy work on the UI thread | Large JSON parsing, crypto, image processing, synchronous I/O |
| P2 | Memory leaks | Listeners, timers, streams, and subscriptions released |
| P2 | Oversized images | Thumbnails, resizing, caching, and compression before upload |
| P2 | Slow start | SDK setup or sequential requests before the first screen |
| P2 | Broken layout | Safe areas, edge-to-edge, keyboard over inputs, small screens, tablets |
| P2 | Native libraries out of date | 64-bit support and 16 KB memory pages on Android |
| P3 | Accessibility gaps | Screen reader labels, large fonts, contrast, touch targets of about 44 to 48 |
| P4 | Dark mode broken | Colors written directly in components |

## 7. Payments
| Level | Problem | What to check |
|---|---|---|
| P0 | The app decides that a payment succeeded | A success callback only triggers a check with the server |
| P1 | Digital goods break store rules | Check the current Apple and Google rules for the release region |
| P2 | Interrupted transactions | A purchase finishes after the app was killed; transactions close only after the server confirms |
| P2 | No restore | Restore purchases, refunds, and grace periods |

## 8. Store and release
| Level | Problem | What to check |
|---|---|---|
| P1 | No account deletion in the app | When users can create accounts. Google Play also asks for a web path |
| P1 | Signing key leaked or without a backup | Keystore not in Git, backed up, Play App Signing on |
| P1 | Release signed with the debug key | `signingConfig` of the release build. With Expo and EAS, check the EAS credentials instead |
| P1 | Privacy declarations do not match | Installed SDKs against the Privacy Label, Data Safety form, and privacy manifest |
| P2 | No forced update or maintenance mode | A minimum version from the server at start. P1 before a first release |
| P2 | Excess permissions | Every permission is used and has a clear reason in `Info.plist` |
| P2 | OTA updates mismatch native code | A correct `runtimeVersion` and a rollback path |
| P2 | Release build never tested | Minification, permissions, and environment differ from debug |
| P2 | Crashes are invisible | Crash reporting on in release, with symbols or source maps uploaded |
| P2 | Tracking before consent | Ads or analytics SDKs start before ATT or consent |
