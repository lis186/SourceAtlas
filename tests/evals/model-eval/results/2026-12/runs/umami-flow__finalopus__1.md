🗺️ SourceAtlas: Flow
───────────────────────────────
🔀 user login (username + password, self-hosted) │ 11 steps (+4 on the 2FA branch)

The main entry point is the `/login` page. The other ways to get a session are the **2FA second step** (`/login/two-factor`, traced below as a branch) and **SSO token exchange** (`POST /api/auth/sso`), which needs an already-authenticated caller and is not part of this flow. Logout is in `src/app/logout/LogoutPage.tsx`.

## Main path

```
1. Page gate (server component)
   📍 src/app/login/page.tsx:6-11
   If DISABLE_LOGIN or CLOUD_MODE is set → renders null (blank page). Otherwise <LoginPage/>.

2. "Already logged in?" probe
   📍 src/app/login/LoginPage.tsx:10-17
   useLoginQuery() → POST /api/auth/verify with whatever Bearer token is in localStorage.
   📍 src/components/hooks/queries/useLoginQuery.ts:10-19  (only runs if no user in the store)
   If it returns a user → router.replace('/'). Shows a spinner while loading.
   └─ [API] src/app/api/auth/verify/route.ts:5-14 → parseRequest (with auth) → getAllUserTeams

3. Form submit
   📍 src/app/login/LoginForm.tsx:22-36, 45-77
   Fields {username, password} are both required on the client. Submits via useUpdateQuery('/auth/login').

4. HTTP client
   📍 src/components/hooks/queries/useUpdateQuery.ts:8-10 → src/components/hooks/useApi.ts:27-30, 47-52
   POSTs JSON to getApiUrl('/auth/login'). Always adds `authorization: Bearer <localStorage token>`
   (on the login call this is a stale token or "Bearer undefined").
   Non-2xx → rejects with Error{message, code, status} (useApi.ts:9-16).
   ═══════════════ [API] client → server boundary ═══════════════

5. Route handler: parse and validate
   📍 src/app/api/auth/login/route.ts:14-19
   parseRequest(request, loginRequestSchema, { skipAuth: true })
   📍 src/lib/request.ts:16-60  Zod safeParse of the body; failure → 400 with the error tree. Auth check skipped.
   📍 src/app/api/auth/login/schema.ts:3-8  {username: string, password: string}

6. User lookup                                                            [DB]
   📍 route.ts:23 → src/queries/prisma/user.ts:60-62 → findUser :29-47
   prisma.user.findUnique where {username: lowercased, deletedAt: null}, selecting the password hash.

7. Password check                                                         [AUTH]
   📍 route.ts:25-27 → src/lib/password.ts:9-11  bcrypt.compareSync (synchronous, blocks the event loop)
   Unknown user or wrong password → 401 {code:'incorrect-username-password'}.

8. 2FA lookup (skipped in CLOUD_MODE)                                     [DB]
   📍 route.ts:30-35  prisma.twoFactorAuth.findUnique({userId})
   If enabled → 2FA branch (B1 below).

9. Mint session token                                                     [AUTH]
   📍 route.ts:52  pwd = sha512(bcrypt hash), so changing the password invalidates the token
   ├─ REDIS_URL set   → src/lib/auth.ts:149-161 saveAuth
   │     [CACHE] redis SET auth:<32-hex> = {userId, role, pwd}  (no TTL: expire=0)
   │     token = createSecureToken({authKey})
   └─ no Redis        → createSecureToken({userId, role, pwd}) (stateless)
   📍 src/lib/jwt.ts:16-18  JWT signed with secret(), then AES-256-GCM encrypted
   📍 src/lib/crypto.ts:18-30, 56-58  key derived with PBKDF2, secret = sha512(APP_SECRET || DATABASE_URL)

10. Load teams and respond                                                [DB]
   📍 route.ts:62-67 → src/queries/prisma/team.ts:92-106
   200 {token, user:{id, username, role, createdAt, isAdmin, teams[]}}
   (Response shape is in src/app/api/auth/login/contract.ts:30-41)
   ═══════════════ server → client ═══════════════

11. Store the session and redirect
   📍 LoginForm.tsx:32-34
   setClientAuthToken(token) → [FILE/storage] localStorage['umami.auth'] (JSON-stringified)
     📍 src/lib/client.ts:8-10, src/lib/storage.ts:1-5
   setUser(user) → zustand store (src/store/app.ts:39-41)
   router.push(consumeReturnUrl() ?? '/')  (src/lib/return-url.ts:22-28)
```

**Later requests:** each API call sends `Bearer <token>`, and `checkAuth` checks it (`src/lib/auth.ts:71-147`). It decrypts the token and rejects partial-auth tokens (:83). If the token carries a `userId`, it reloads the user from the DB and compares the `pwd` fingerprint (:93-100). If it carries an `authKey`, it does a Redis GET and then the same fingerprint check (:101-111).

## Branches

| Condition | Where | Effect |
|---|---|---|
| `DISABLE_LOGIN` / `CLOUD_MODE` | page.tsx:7 | The login page renders nothing. **The API route is not gated**, so `POST /api/auth/login` still works. |
| `CLOUD_MODE` | route.ts:33-35 | The 2FA lookup is skipped completely (2fa/verify returns 404 in cloud). |
| `REDIS_URL` | route.ts:56-60, redis.ts:106 | Opaque Redis-backed session key vs. a self-contained encrypted JWT. |
| **B1: 2FA enabled for the user** | route.ts:37-50 | If `isTwoFactorConfigured()` is false → 503. Otherwise returns `{requiresTwoFactor, partialToken}`, a 5-minute token of type `partial-auth`. |
| B2: client stores the partial token | LoginForm.tsx:27-30 | `sessionStorage['umami.partial-token']` → `/login/two-factor` |
| B3: 2FA page reads the token | LoginTwoFactorPage.tsx:34-42 | Reads the token once and deletes it from sessionStorage. Missing token → back to `/login`. |
| B4: verify | api/2fa/verify/route.ts:21-150 | Partial token sent as Bearer (useTwoFactorVerifyMutation.ts:17-19). Lockout check [DB `twoFactorRateLimit`, 5 tries → 15 min, rate-limit.ts:4-40]. Then either TOTP (replay check, mark used) or backup code (atomic `updateMany used=false→true`, :96-108). Then the same token minting as steps 9-10. |

## Error handling

| Failure | Server response | What the user sees |
|---|---|---|
| Body is not `{username, password}` strings | 400 + Zod tree (request.ts:33) | `getErrorMessage(error)` in the form (LoginForm.tsx:47) |
| Unknown user / wrong password / deleted user | 401 `incorrect-username-password` | The same message for all three cases, so nothing leaks through the message |
| 2FA enabled but server 2FA config missing | 503 (route.ts:38-40) | Error in the form; the user cannot log in at all |
| DB / Redis down | Unhandled throw → Next.js 500 | Generic error; there is no try/catch on the route |
| 2FA wrong code / locked | 400 with `lockedUntil`, or 429 | Lock countdown UI (LoginTwoFactorPage.tsx:69-73) |
| Partial token expired (over 5 min) | 401 `two-factor-error-invalid-partial-token` | Error shown. The token was already removed from sessionStorage, so the user must start again at `/login` |

## Boundaries

- **[API]** `POST /api/auth/login`, `POST /api/auth/verify`, `POST /api/2fa/verify`
- **[DB]** `user` (lookup by username), `twoFactorAuth`, `team`/`teamUser` (teams), and on the 2FA branch: `twoFactorRateLimit`, `twoFactorBackupCode`, plus OTP replay records
- **[CACHE]** Redis `auth:<key>` → `{userId, role, pwd}`, with no expiry
- **[Storage]** `localStorage['umami.auth']` holds the full session token. `sessionStorage['umami.partial-token']` holds the 2FA partial token. `sessionStorage['umami.return-url']` holds the return URL.
- **[Crypto]** bcryptjs, jsonwebtoken, node:crypto AES-256-GCM + PBKDF2 (10k iterations on every encrypt/decrypt)

## Side effects and state

- **Password-only login writes nothing to the DB.** There is no last-login timestamp, no audit row and no failed-attempt counter.
- With Redis, every successful login adds one permanent Redis key.
- On the client: the token goes to localStorage and the user object goes to the zustand `app` store.

## Notable findings

1. ⚠️ **Sessions never expire.** The stateless token is minted without `expiresIn` (route.ts:59), and the Redis key is saved with `expire=0`, so no TTL (auth.ts:155). A session ends only on logout, a password change (the `pwd` fingerprint), or user deletion. Compare SSO, which uses an 86400s TTL (sso/route.ts:20).
2. ⚠️ **The password step has no rate limit or lockout.** Only the 2FA step is rate-limited, and there is no middleware or proxy file in `src/`. Brute-forcing passwords is only slowed down by bcrypt.
3. ⚠️ **Possible username enumeration by timing (inferred).** bcrypt runs only when the user exists (route.ts:25), so wrong-username replies come back noticeably faster than wrong-password replies.
4. **Return URL is dead code.** `setReturnUrl` is never called anywhere in `src/`, so `consumeReturnUrl()` always returns null and login always lands on `/`.
5. **`DISABLE_LOGIN` hides only the UI.** The API route still authenticates credentials.
6. **`twoFactorRequired` (user, team or global) is not checked at login.** `findUser` selects it (user.ts:44), but route.ts ignores it. Users who must set up 2FA but haven't still get a full session. Enforcement seems to happen later, in the UI and `/api/2fa/status`. *Inferred, not fully traced.*
7. Logic is duplicated: the token minting and response building in login/route.ts:51-67 and 2fa/verify/route.ts:133-149 are nearly identical, so they can drift apart.
8. `useApi` sends a leftover `Bearer` header on the login call. It does no harm (`skipAuth`), but it can be confusing when reading request logs.

**Suggested next commands**
- `/atlas.flow "authenticated API request checkAuth"`: follow token validation, API keys and share tokens on every request.
- `/atlas.impact src/lib/auth.ts`: see what depends on `saveAuth` and `checkAuth` before changing token expiry.