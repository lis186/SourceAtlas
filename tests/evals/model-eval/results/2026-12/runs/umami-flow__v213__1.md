User Login
==========

Entry Point: `src/app/login/LoginForm.tsx:24` → `POST /api/auth/login` (`src/app/api/auth/login/route.ts:14`)

| Step | Operation | Location |
|---|---|---|
| 1 | The form submits through `useUpdateQuery('/auth/login')` | `LoginForm.tsx:22-25` |
| 2 | The server validates the body with `loginRequestSchema` and `skipAuth` | `route.ts:15`, `schema.ts:3` |
| 3 | 💾 `getUserByUsername` looks the user up with a lowercased username | `queries/prisma/user.ts:60` |
| 4 | 🔒 `checkPassword` runs bcrypt `compareSync`. A failure returns 401 `incorrect-username-password` | `lib/password.ts:9`, `route.ts:25-27` |
| 5 | 🔒 If 2FA is enabled (skipped in cloud mode), the server returns `{requiresTwoFactor, partialToken}` with a 5-minute expiry | `route.ts:33-50` |
| 6 | The client stores the partial token in `sessionStorage` and goes to `/login/two-factor`. That page verifies at `/api/2fa/verify` | `LoginForm.tsx:27-30`, `LoginTwoFactorPage.tsx` |
| 7 | 🔒 The server binds the token to the password hash with `pwd = hash(user.password)` | `route.ts:52` |
| 8 | ⚡ The token comes from `saveAuth` (Redis-backed) if Redis is enabled. Otherwise it is a stateless `createSecureToken` | `route.ts:56-60`, `lib/auth.ts:149` |
| 9 | 💾 `getAllUserTeams` loads the user's teams and the server returns `{token, user}` | `route.ts:62-67` |
| 10 | The client calls `setClientAuthToken` and `setUser`, then redirects to `consumeReturnUrl() ?? '/'` | `LoginForm.tsx:32-34` |

Flow Diagram:
`LoginForm.handleSubmit()` → `POST /api/auth/login` → `parseRequest()` → `getUserByUsername()` → `checkPassword()` → [2FA check → `partialToken` → `/login/two-factor`] → `hash(pwd)` → `saveAuth()` or `createSecureToken()` → `getAllUserTeams()` → `setClientAuthToken()` → `router.push()`

Notable Patterns:
- 🔒 A password change invalidates old tokens. `checkAuth` compares `hash(user.password)` with `payload.pwd` (`lib/auth.ts:~95`). Legacy tokens without `pwd` are still accepted.
- 🔒 `checkAuth` rejects partial 2FA tokens as sessions (`lib/auth.ts:~80`).
- ⚠️ The login route doesn't appear to rate-limit attempts. I didn't check for middleware.
- ⚠️ When the user doesn't exist, the route skips bcrypt, so response timing may reveal which usernames exist (`route.ts:25`). Both cases return the same error code.
- ⚠️ `compareSync` is synchronous bcrypt and blocks the event loop.
- 🔒 If 2FA is enabled but not configured on the server, login returns 503 instead of falling back to a password-only session (`route.ts:38-40`).
- Session restore on later page loads uses `useLoginQuery`, which posts to `/auth/verify` (`useLoginQuery.ts:13`).

I read `route.ts`, `LoginForm.tsx`, `useLoginQuery.ts` and parts of `lib/auth.ts`. I didn't open `LoginTwoFactorPage.tsx` past line 60 or the `/api/2fa/verify` route, so step 6 is inferred from names.

📊 Mode: Standard | Confidence: ~85% | Depth: 5

💾 Saved to `.sourceatlas/flows/user-login.md`