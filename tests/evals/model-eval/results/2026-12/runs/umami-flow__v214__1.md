🗺️ SourceAtlas: Flow
───────────────────────────────
🔀 user login │ 11 steps (8 on the password path, 3 more for 2FA)

**Entry:** the `/login` page, which calls `POST /api/auth/login`. Other entry points I didn't trace: `/api/auth/sso`, and the `/login/two-factor` page, which is the second half of the same flow.

## Main path (password only)
1. 📍 `src/app/login/page.tsx:6`: this server page renders nothing if `DISABLE_LOGIN` or `CLOUD_MODE` is set.
2. 📍 `src/app/login/LoginPage.tsx:8-18`: the wrapper calls `useLoginQuery()`. If a user is already in the store, it runs `router.replace('/')`.
3. 📍 `src/components/hooks/queries/useLoginQuery.ts:13`: `[API]` `POST /auth/verify` with the stored bearer token, only when there is no user in the store. The server side is `src/app/api/auth/verify/route.ts:6`, which runs `checkAuth` and returns the user and teams.
4. 📍 `src/app/login/LoginForm.tsx:22-37`: the form has username and password, both required (`:55`, `:64`). It submits through `useUpdateQuery('/auth/login')` (`src/components/hooks/queries/useUpdateQuery.ts:9`) to `[API]` `POST /api/auth/login`.
5. 📍 `src/app/api/auth/login/route.ts:15`: `parseRequest(..., loginRequestSchema, {skipAuth:true})` validates the body.
6. 📍 `route.ts:23`: `[DB]` `getUserByUsername` (`src/queries/prisma/user.ts:60`) lower-cases the username and loads the password hash.
7. 📍 `route.ts:25`: `checkPassword` (`src/lib/password.ts:10`) uses bcryptjs `compareSync`. A failure returns 401 `incorrect-username-password`.
8. 📍 `route.ts:52-60`: `[AUTH]` the token is bound to the password through `pwd = hash(user.password)`.
   - **Redis enabled:** `saveAuth` (`src/lib/auth.ts:136`) stores `{userId, role, pwd}` under `auth:<key>` in Redis. It returns an encrypted JWT containing `{authKey}`, and the record has no expiry.
   - **Redis disabled:** a stateless `createSecureToken({userId, role, pwd}, secret())` (`src/lib/jwt.ts:16`), with no `expiresIn`.
9. 📍 `route.ts:62-67`: `[DB]` `getAllUserTeams`, then the response `{token, user:{id, username, role, createdAt, isAdmin, teams}}`.
10. 📍 `LoginForm.tsx:32-34`: `setClientAuthToken` (`src/lib/client.ts:7`) writes it under the `umami.auth` key (`src/lib/constants.ts:2`). Then `setUser` updates the store, and `router.push(consumeReturnUrl() ?? '/')` navigates.
11. **Later requests:**
    - `src/components/hooks/useApi.ts:28` adds `Authorization: Bearer <token>` to each request.
    - The server's `checkAuth` (`src/lib/auth.ts:62`) decrypts the token and finds the user, through the Redis `authKey` or the `userId`.
    - It rejects the token when `hash(user.password) !== pwd` (`:88-90`, `:100-104`).

## 2FA branch (self-hosted only)
- 📍 `route.ts:33-35`: `[DB]` `twoFactorAuth.findUnique`. This is skipped when `CLOUD_MODE` is set.
- `route.ts:37-49`: if 2FA is enabled and `TWO_FACTOR_ENCRYPTION_KEY` is missing or invalid (`src/lib/two-factor/crypto.ts:11`), the response is 503. Otherwise it returns `{requiresTwoFactor:true, partialToken}`. The token has type `partial-auth` and expires in 5 minutes. No session is created at this point.
- `LoginForm.tsx:27-30`: the partial token goes into `sessionStorage['umami.partial-token']`, and the app navigates to `/login/two-factor`.
- `src/app/login/two-factor/LoginTwoFactorPage.tsx:34-42`: the page reads and deletes the stored token. It redirects to `/login` if there is none. The OTP auto-submits at 6 digits (`:119`), or the user can enter a backup code instead.
- `src/components/hooks/queries/useTwoFactorVerifyMutation.ts:17`: `[API]` `POST /api/2fa/verify` with the partial token as the bearer.
- `src/app/api/2fa/verify/route.ts:22-64`:
  - It returns 404 in cloud mode.
  - It checks the partial token's type (`:37`), loads the user, and confirms 2FA is enabled.
  - `:66` applies the rate limit from `src/lib/two-factor/rate-limit.ts`: 5 failures lock the account for 15 minutes and return 429 with `lockedUntil`.
  - **Backup code** (`:80-110`): `[DB]` it is matched against the unused hashed codes. `updateMany where used:false` then consumes it atomically.
  - **TOTP** (`:112-130`): it checks for a replay with `isOtpReplayed`, decrypts the secret, and runs `verifyTotp`. On success `markOtpUsed` records it. Any failure calls `recordFailedAttempt`, a serializable transaction that retries up to 3 times on P2034.
  - **Success:** the token is minted exactly as on the password path (`:133-148`), and the response is `{token, user}`.
- `LoginTwoFactorPage.tsx:66-68`: it stores the token and user, then redirects to the return URL or `/`. Errors are handled at `:70-73`. A `lockedUntil` value disables the form and shows a countdown.

## Branches
| Switch | Effect |
|---|---|
| `DISABLE_LOGIN` or `CLOUD_MODE` | `/login` renders nothing (`login/page.tsx:6`). |
| `CLOUD_MODE` | 2FA is skipped at login (`route.ts:33`), and `/api/2fa/verify` returns 404. |
| `redis.enabled` | The session token points to a Redis record instead of being self-contained. |
| User has 2FA enabled | The login takes the partial-token flow. |
| Backup code or TOTP | Each has its own verifier and its own way of being consumed. |

## Error handling
- **Server:**
  - A bad body returns the `parseRequest` error (`route.ts:17`).
  - A wrong username or password returns 401 with the same message for both cases.
  - Misconfigured 2FA returns 503.
  - A wrong or expired partial token returns 401 `two-factor-error-invalid-partial-token`.
  - A wrong code returns 400, with `lockedUntil` when it applies.
  - A locked account returns 429.
- **Client:** `useUpdateQuery` exposes `error`, which the form shows through `getErrorMessage` (`LoginForm.tsx:47`). The 2FA page keeps its own error state (`:73`).
- **Not logged in:** when `useLoginQuery` fails, `App.tsx:47-51` does a full-page redirect to `/login`, or to `cloudUrl/login` in cloud mode.

## Boundaries
- **`[DB]` Prisma:** `user`, team membership, `twoFactorAuth`, `twoFactorBackupCode`, `twoFactorRateLimit`.
- **`[CACHE]` Redis:** the optional `auth:<key>` session record.
- **Browser storage:** `umami.auth` (the session token, in whatever backend `lib/storage` uses, which I didn't read), `sessionStorage['umami.partial-token']`, and `umami.return-url`.
- **Crypto:** bcryptjs, jsonwebtoken, and AES encryption of the JWT with `secret()`.

## Notable findings
- **The return URL is never set.** `setReturnUrl` (`src/lib/return-url.ts:16`) has no caller in `src` apart from its definition. `consumeReturnUrl()` therefore always yields `/`, and the unauthenticated redirect at `App.tsx:49` doesn't keep the page the user wanted.
- **Session tokens never expire.** Neither the stateless token (`route.ts:59`) nor the Redis record (`saveAuth` with `expire=0`) has a lifetime. Revocation depends on a password change (the `pwd` binding) or logout, whose server code I didn't trace.
- **The password step has no throttling in the code I read.** Only the 2FA step is rate-limited, and the bcrypt compare is synchronous (`password.ts:10`).
- **Usernames can leak through timing.** For an unknown user, `checkPassword` is skipped (`route.ts:25`). The error message is the same either way, but the response time may not be.
- **The token sits in browser storage.** It is available to any script running on the page (inferred: I didn't read `lib/storage.ts`).
- **The partial token can't be used as a session.** `checkAuth` rejects it explicitly (`auth.ts:70-76`).
- **Not traced:** `/api/auth/sso`, the logout route's server logic, `lib/storage.ts`, and `lib/two-factor/totp.ts`.

## Suggested next
- `/atlas.flow "logout and session invalidation"`
- `/atlas.impact src/lib/auth.ts`

💾 Saved to .sourceatlas/flows/user-login.md