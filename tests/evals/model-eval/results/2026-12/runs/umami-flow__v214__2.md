🗺️ SourceAtlas: Flow
───────────────────────────────
🔀 user login │ 11 steps (plus an optional 2FA sub-flow)

**Entry:** `/login` page → `POST /api/auth/login`. SSO (`src/app/api/auth/sso`) is another entry point that I didn't read.

## Main path
1. 📍 `src/app/login/LoginPage.tsx:10`: `useLoginQuery()` calls `POST /auth/verify` (`useLoginQuery.ts:13`) when the store has no user. If the stored token is still valid, it does `router.replace('/')` (`LoginPage.tsx:14-16`).
2. 📍 `LoginForm.tsx:22,24`: submitting calls `useUpdateQuery('/auth/login')` with `{username, password}`. `useApi.ts:28` also attaches `Authorization: Bearer <stored token>`, which may be stale.
3. 📍 `api/auth/login/route.ts:15`: `parseRequest(..., {skipAuth:true})` validates against the zod schema (`schema.ts:3-8`). A bad body returns 400.
4. 📍 `route.ts:23` `[DB]`: `getUserByUsername` (`queries/prisma/user.ts:60`) lowercases the username, filters out soft-deleted users and selects the password hash.
5. 📍 `route.ts:25` `[AUTH]`: bcrypt `compareSync` (`lib/password.ts:10`). A failure returns 401 `incorrect-username-password`, the same response for an unknown user and a wrong password.
6. 📍 `route.ts:33-35` `[DB]`: unless `CLOUD_MODE` is set, it loads the user's `twoFactorAuth` row.
7. 📍 `route.ts:37-49`, the 2FA branch:
   - If 2FA is enabled but not configured on the server, it returns 503.
   - Otherwise it issues a 5-minute `partial-auth` token and returns `{requiresTwoFactor, partialToken}`.
   - `LoginForm.tsx:27-30` stores the token in `sessionStorage['umami.partial-token']` and pushes `/login/two-factor`.
   - `LoginTwoFactorPage.tsx:34-42` reads and removes the token, or redirects to `/login` if it's missing. `:65` posts the code with the partial token as the Bearer.
   - `api/2fa/verify/route.ts:36-131` `[AUTH]` checks the partial token type, then the rate limit (`:66`). It then verifies a backup code (`:80-110`, single-use via `updateMany`) or a TOTP code with replay prevention (`:112-130`). It mints the full token at `:133-142`.
8. 📍 `route.ts:52`: `pwd = hash(user.password)`, which binds the token to the current password.
9. 📍 `route.ts:56-60` `[CACHE]`:
   - With Redis, `saveAuth` (`lib/auth.ts:149-161`) writes `{userId, role, pwd}` to `auth:<random>` and returns a JWT containing `{authKey}`.
   - Without Redis, it returns a stateless encrypted JWT `{userId, role, pwd}`.
10. 📍 `route.ts:62-67` `[DB]`: `getAllUserTeams`, then it responds `{token, user:{id, username, role, createdAt, isAdmin, teams}}`.
11. 📍 `LoginForm.tsx:32-34`: `setClientAuthToken` writes to localStorage `umami.auth` (`lib/client.ts:8`) and `setUser` updates the store. The router then goes to `consumeReturnUrl() ?? '/'` (`lib/return-url.ts:22`), which only accepts same-origin paths.

**Later requests:** `checkAuth` (`lib/auth.ts:71-147`) works through these checks:
- It handles API keys on a separate path.
- It rejects partial tokens (`:83`).
- It loads the user by `userId`, or by the Redis `authKey`.
- It rejects the token if `hash(user.password) !== pwd` (`:98`, `:108`).

## Branches
- **`CLOUD_MODE`:** 2FA is skipped at login (`route.ts:33`), and `/api/2fa/verify` returns 404 (`verify/route.ts:22`).
- **Redis on or off:** the token is either a session reference or a stateless JWT.
- **2FA:** off, or on with a TOTP code or a backup code.

## Error handling
- **Server:** 401 for bad credentials, 400 for a bad body, 503 if 2FA is misconfigured. 2FA verify returns 429 with `lockedUntil`, or 400 for an invalid or reused code.
- **Client:** `handleResponse` (`useApi.ts:11-17`) rejects with `{message, code, status}`. `LoginForm` shows `getErrorMessage(error)`. The 2FA page runs a lock countdown (`LoginTwoFactorPage.tsx:70-73`).

## Boundaries
- **DB:** `user`, `twoFactorAuth`, and the backup-code table.
- **Redis:** `auth:*` keys.
- **Browser:** localStorage holds `umami.auth`. sessionStorage holds `umami.partial-token` and `umami.return-url`. No cookies are used.

## Notable findings
- **No throttling on the password step.** Rate limiting exists only on 2FA verify. This is inferred from `route.ts`, and I didn't check the proxy or middleware.
- **Sessions never expire.** There's no `expiresIn` (`route.ts:59`) and no Redis TTL (`:57`). Only a password change invalidates a token.
- **The token sits in localStorage**, so any XSS can read it.
- **`twoFactorRequired` isn't checked at login.** It's selected in `user.ts:44`, but a grep finds it used only in the admin routes. Enforcement may happen elsewhere, or not at all.
- **The return URL is probably never set.** `setReturnUrl` has no callers in `src` (inferred from grep), so `consumeReturnUrl()` normally returns null and users always land on `/`.

**Next:**
- `/atlas.flow "2fa setup"`
- `/atlas.impact src/lib/auth.ts`

💾 Saved to .sourceatlas/flows/user-login.md

The saved file is a condensed copy of this trace, not the full text.