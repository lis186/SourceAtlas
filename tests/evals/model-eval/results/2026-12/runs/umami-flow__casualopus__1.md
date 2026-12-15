Login is username and password, with optional TOTP two-factor. The server issues an encrypted bearer token, and the browser stores it in localStorage and sends it on every API call.

## 1. Client: the login form
`src/app/login/LoginForm.tsx` POSTs `{ username, password }` to `/api/auth/login`. What happens next depends on the response:
- **Normal login:** it calls `setClientAuthToken(response.token)`, which saves the token in localStorage under the key `umami.auth` (`src/lib/client.ts`, `src/lib/constants.ts:2`). It then puts the user in the app store and redirects to the saved return URL or `/`.
- **2FA required:** it stores `partialToken` in `sessionStorage` and sends the user to `/login/two-factor`.

## 2. Server: `POST /api/auth/login`
In `src/app/api/auth/login/route.ts`:
1. It validates the body with `loginRequestSchema` (`skipAuth: true`, because the caller has no session yet).
2. It loads the user with their password hash and checks the password with bcrypt (`src/lib/password.ts`). A missing user and a wrong password both return the same `incorrect-username-password` 401, so the response doesn't reveal which usernames exist.
3. **2FA check:** this only happens when `CLOUD_MODE` is off. If the user has 2FA enabled, it returns `{ requiresTwoFactor: true, partialToken }`. The partial token is valid for 5 minutes and has `type: 'partial-auth'`. If the 2FA server config is missing, it returns 503 instead.
4. Otherwise it issues a session token. The token includes `pwd = hash(user.password)`, a fingerprint of the password hash, so changing the password invalidates existing sessions. There are two modes:
   - **Redis enabled:** `saveAuth()` (`src/lib/auth.ts:149`) stores `{ userId, role, pwd }` in Redis under a random key `auth:<key>`. The token itself contains only `{ authKey }`, which makes it a server-side session.
   - **No Redis:** the token carries `{ userId, role, pwd }` directly, which makes it stateless.
5. It returns `{ token, user: { id, username, role, isAdmin, teams, ... } }`.

## 3. Token format
`createSecureToken` (`src/lib/jwt.ts:16`) signs a JWT and then encrypts the whole JWT. Both steps use `secret()`, which is a hash of `APP_SECRET`, or of `DATABASE_URL` if `APP_SECRET` isn't set (`src/lib/crypto.ts:56`). `parseSecureToken` decrypts and then verifies, and returns `null` on any failure.

## 4. Second step: `POST /api/2fa/verify`
In `src/app/api/2fa/verify/route.ts`, the client sends the partial token as `Authorization: Bearer …`, along with either a 6-digit TOTP code or a backup code. The route:
- rejects any token whose type isn't `partial-auth`
- applies rate limiting and lockout (`checkRateLimit` / `recordFailedAttempt`)
- blocks reuse of a TOTP code that was already accepted (`isOtpReplayed` / `markOtpUsed`)
- marks a backup code as used with a conditional `updateMany`, so the same code can't succeed twice in parallel requests

On success it issues the same kind of full session token as step 2.

## 5. Authenticating later requests
`useApi` (`src/components/hooks/useApi.ts:28`) attaches `authorization: Bearer <token>` to every API call. On the server, `checkAuth` (`src/lib/auth.ts:71`) handles it:
1. If the bearer value looks like an API key and API keys are enabled, it goes to `checkApiKeyAuth` instead.
2. Otherwise it parses the secure token and **rejects partial-auth tokens**, so a password alone never gives a session.
3. It resolves the user from `userId` (stateless mode) or from the Redis `authKey` lookup.
4. If the token has a `pwd` fingerprint that doesn't match the current password hash, it rejects the token. Older tokens without `pwd` are still accepted.
5. If there's no user, it can fall back to a share token (the `x-umami-share-*` headers). Share tokens are only accepted when the share-context header is present and the token type is `share`.
6. It returns `{ user, authType: 'session' | 'share' | 'api-key', ... }`. Role checks then go through `hasPermission` / `ROLE_PERMISSIONS`.

## Things worth knowing
- **Logout:** there's a `src/app/api/auth/logout` route and `removeClientAuthToken()` in `src/lib/client.ts`; I didn't read the route itself. In stateless mode a token can't be revoked on the server; it stops working only when the password changes, which changes the fingerprint. Session tokens are signed without an `expiresIn`, so they don't expire on their own.
- **Secret:** if `APP_SECRET` isn't set, the signing and encryption secret comes from `DATABASE_URL`. Rotating either one logs everyone out.
- **No login rate limiting:** password attempts at `/api/auth/login` aren't rate limited in this route. Only the 2FA step has lockout.