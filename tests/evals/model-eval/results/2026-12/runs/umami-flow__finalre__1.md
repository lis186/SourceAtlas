🗺️ SourceAtlas: Flow
───────────────────────────────
🔀 user login (username/password, optional 2FA) │ 12 steps

Paths below are relative to the repo root. `src/` is omitted from the left column only when it's obvious. Everything here was read directly unless it's marked *(inferred)*.

## Main path

```
Browser
1. 📍 src/app/login/page.tsx:6-11            Server component. Renders null if DISABLE_LOGIN or CLOUD_MODE is set.
2. 📍 src/app/login/LoginPage.tsx:9-21       LoginPageWrapper calls useLoginQuery().
   └─ 📍 components/hooks/queries/useLoginQuery.ts:10-20
      [API] POST /auth/verify with the stored Bearer token. This only runs when there is no user in the store.
      If it succeeds, setUser() runs and the page does router.replace('/'), so a user who is already logged in skips the form.
3. 📍 app/login/LoginForm.tsx:20-37          The form has username and password fields, both required. It submits through
   useUpdateQuery('/auth/login'), which maps to post(path, data) (hooks/queries/useUpdateQuery.ts:8-10).
   └─ 📍 components/hooks/useApi.ts:28       Adds `authorization: Bearer ${getClientAuthToken()}` to every request, even this one.

Server: POST /api/auth/login
4. 📍 app/api/auth/login/route.ts:13         parseRequest(request, loginRequestSchema, { skipAuth: true })
   ├─ 📍 app/api/auth/login/schema.ts:3-8    Zod schema: { username: string, password: string }
   └─ 📍 lib/request.ts:30-33,51             An invalid body returns 400. skipAuth means checkAuth is not called.
5. 📍 route.ts:21 → queries/prisma/user.ts:60-61,30-47   [DB]
   getUserByUsername lowercases the username and calls findUnique with deletedAt: null, selecting the password hash.
6. 📍 route.ts:23 → lib/password.ts:9-10     bcrypt.compareSync(password, hash)
   If the user is not found or the password is wrong, the route returns 401 { code: 'incorrect-username-password' } (route.ts:24).
7. 📍 route.ts:27-30                         [DB] 2FA lookup: prisma.client.twoFactorAuth.findUnique({ userId }).
   The lookup is skipped in CLOUD_MODE, so 2FA does not apply there.
   ── Branch A: 2FA enabled (route.ts:32-44) ──
      • If TWO_FACTOR_ENCRYPTION_KEY is missing or invalid, the route returns 503 (route.ts:33-35; lib/two-factor/crypto.ts:11-14).
      • Otherwise it issues a 5-minute `partial-auth` token (route.ts:37-43) and returns { requiresTwoFactor, partialToken }.
      • Client: LoginForm.tsx:24-28 stores it in sessionStorage 'umami.partial-token' and pushes /login/two-factor.
      • app/login/two-factor/LoginTwoFactorPage.tsx:35-42 reads and removes the stored token.
        If it is missing, the page does router.replace('/login') (:37, :58).
      • [API] POST /api/2fa/verify, app/api/2fa/verify/route.ts:21-150:
          - Returns 404 in CLOUD_MODE (:22). The Bearer token must be a partial-auth token (:36-39).
          - Checks the 2FA configuration (:41) and parses the body, which is either {token: 6 chars} or {backupCode} (:26-29,45).
          - Loads the user (:51) and re-checks that 2FA is enabled (:57-64).
          - [DB] Rate limit check, returning 429 (:66-78). On a wrong code it calls recordFailedAttempt.
          - Backup code path (:80-110): [DB] marks the code used with updateMany where used:false, which makes it single-use.
          - TOTP path (:111-130): checks OTP replay, decrypts the stored secret, calls verifyTotp, then markOtpUsed and resetRateLimit.
          - Mints the full token (:133-142, same logic as step 8) and returns { token, user } (:146-149).
      • The client then calls setClientAuthToken(data.token) and does router.push(consumeReturnUrl() ?? '/') (LoginTwoFactorPage.tsx:66-68).
8. 📍 route.ts:46-54                         Token minting (no 2FA)
   • pwd = hash(user.password), a SHA of the bcrypt hash, so a password change invalidates old tokens (lib/crypto.ts:48-50).
   • If redis.enabled, saveAuth({userId, role, pwd}) runs:
     [CACHE] redis.client.set('auth:<16 random bytes hex>', data) (lib/auth.ts:149-161),
     and the token is createSecureToken({authKey}, secret()).
     The set has no expiry because expire defaults to 0.
   • Otherwise a stateless token is used: createSecureToken({userId, role, pwd}, secret()) (lib/jwt.ts:16-18).
     That is a JWT, encrypted with secret() = hash(APP_SECRET || DATABASE_URL) (lib/crypto.ts:56-58).
9. 📍 route.ts:56-61  [DB] getAllUserTeams(id), then the response is json({ token, user: { id, username, role, createdAt, isAdmin, teams } }).

Back in the browser
10. 📍 LoginForm.tsx:29-32
    • setClientAuthToken(response.token) writes localStorage 'umami.auth' (lib/client.ts:8-10; constants.ts:2; lib/storage.ts:1-5).
    • setUser(response.user) updates the app store.
11. 📍 LoginForm.tsx:32 → lib/return-url.ts:22-28
    consumeReturnUrl() reads and clears sessionStorage 'umami.return-url'.
    It only accepts same-origin paths that start with '/', and rejects '//', '/\' and CR/LF (:6-14). The fallback is '/'.
12. Every later request goes through useApi.ts:28 (Bearer token).
    Server-side, parseRequest → checkAuth (lib/auth.ts:71-147) validates it. See the validation section below.
```

## Token validation on later requests (`lib/auth.ts:71-147`)
- If the token is an API key and API keys are enabled, `checkApiKeyAuth` runs (:74-76).
- `parseSecureToken` decrypts the token and verifies the JWT (:78).
- A `partial-auth` token is rejected as a session (:83-86).
- If the payload has `userId`, the user is loaded and `payload.pwd` is compared to `hash(user.password)`. A mismatch gives null (:93-100).
- If the payload has `authKey` and redis is enabled, the key is fetched from redis, the user is loaded, and the same `pwd` check applies (:101-111).
- With no user and no share token, the result is null, which becomes 401 (`lib/request.ts:54-55`).

## Branches
- **CLOUD_MODE**: the `/login` page renders nothing (`page.tsx:7`), 2FA is skipped (`route.ts:27-29`), and `/api/2fa/verify` returns 404.
- **DISABLE_LOGIN**: the login, logout and two-factor pages render null (`login/page.tsx:7`, `logout/page.tsx:7`, `two-factor/page.tsx:6`). I only grepped for this variable, so I don't know how auth is bypassed elsewhere.
- **Redis on or off**: a session is either an opaque `authKey` pointing at a redis entry, or a self-contained encrypted JWT (`route.ts:49-54`).
- **2FA**: per-user `twoFactorAuth.isEnabled`. A backup code can replace the TOTP code.
- **Already logged in**: the `/auth/verify` check redirects to `/` (`LoginPage.tsx:13-17`).

## Error handling
| Failure | Response | What the user sees |
|---|---|---|
| Invalid body | 400 from `badRequest(treeifyError)` | The form shows an error. |
| Unknown user or wrong password | 401, code `incorrect-username-password` | `getErrorMessage(error)` maps the code through `getMessage` (`useMessages.ts:19-21`) and shows it in `<Form error=…>` (`LoginForm.tsx:47`). |
| 2FA enabled but key not configured | 503 | Generic service-unavailable message. |
| Wrong or expired partial token at verify | 401 `two-factor-error-invalid-partial-token` | Error on the 2FA page. |
| Wrong TOTP or backup code | 400, with `lockedUntil` when locked | Error on the 2FA page. |
| Rate limited | 429 `two-factor-error-too-many-attempts` | Error on the 2FA page. |
| Replayed OTP | 400 `two-factor-error-code-used` | Error on the 2FA page. |

## Boundaries
- **[DB]** (Prisma): `user` (lookup by username, filtered with `deletedAt: null`), `twoFactorAuth`, `twoFactorBackupCode`, and teams via `getAllUserTeams`.
- **[CACHE]** Redis: the `auth:<key>` session record, plus the 2FA rate-limit and replay stores. I didn't open those two modules, so *(inferred)* from the imports.
- **[AUTH]** Secrets: `APP_SECRET` (or `DATABASE_URL`) for token signing and encryption, and `TWO_FACTOR_ENCRYPTION_KEY` for the TOTP secret.
- **Browser storage**: localStorage `umami.auth` (the session token), sessionStorage `umami.partial-token` and `umami.return-url`.
- **Libraries**: bcryptjs, jsonwebtoken.

## Notable findings
1. **Redis sessions never expire.** `saveAuth(data)` is called without `expire` (`route.ts:50`, `auth.ts:149,155`), so the entry persists until it is deleted elsewhere. The stateless JWT has no `expiresIn` either (`route.ts:52`). Sessions therefore last until the password changes. The logout path wasn't read.
2. **No rate limiting on `/api/auth/login`.** Only the 2FA verify step has throttling and lockout. I didn't read any middleware, so I can't rule out a limit outside the route.
3. **User enumeration timing.** When the username doesn't exist, the route returns before running bcrypt (`route.ts:23` short-circuits). Response time can reveal whether a username exists. The error message itself is the same for both cases.
4. **2FA is not enforced at the password step for users who haven't enrolled.** `user.twoFactorRequired` is selected in the query (`user.ts` `findUser`), but `route.ts` only checks `twoFactor.isEnabled`. I didn't grep whether the flag is enforced elsewhere, so treat this as unverified.
5. **Bearer token sent on login.** `useApi` attaches the stored token even to `/auth/login`. This is harmless because `skipAuth` is set, but a stale token travels along.
6. **Partial-token hardening is good.** It is rejected in `checkAuth` (`auth.ts:83-86`), expires in 5 minutes, and the verify route re-checks the user and 2FA state.

Suggested next commands:
- `/atlas.flow "logout and session invalidation" --save`
- `/atlas.flow "permission path for API requests (checkAuth)"`