User Login
===========

Entry Point: `src/app/login/LoginForm.tsx:20` (UI) → `src/app/api/auth/login/route.ts:14` (`POST /api/auth/login`)

┌──────┬────────────────────────────────────────────────────────┬──────────────────────────────────┐
│ Step │ Operation                                              │ Location                         │
├──────┼────────────────────────────────────────────────────────┼──────────────────────────────────┤
│  1   │ Form submit → `useUpdateQuery('/auth/login')`          │ login/LoginForm.tsx:20           │
│  2   │ `parseRequest` with `loginRequestSchema` (skipAuth)    │ auth/login/route.ts:15, schema.ts│
│  3   │ `getUserByUsername` (lowercased, non-deleted) 💾       │ queries/prisma/user.ts:60        │
│  4   │ `checkPassword` (bcrypt) → 401 on failure 🔒           │ lib/password.ts:9, route.ts:25   │
│  5   │ 2FA check (skipped in CLOUD_MODE)                      │ route.ts:33                      │
│  5a  │ If enabled: 5-minute partial token, `requiresTwoFactor`│ route.ts:42-49                   │
│  6   │ `pwd = hash(user.password)` binds token to the password│ route.ts:52                      │
│  7   │ Redis on: `saveAuth` stores the session, token is `{authKey}`. Redis off: `createSecureToken` makes a stateless JWT plus encryption │ route.ts:56-60, lib/auth.ts:149, lib/jwt.ts:16 │
│  8   │ `getAllUserTeams`, return `{token, user}` 💾           │ route.ts:62                      │
│  9   │ `setClientAuthToken`, `setUser`, redirect              │ LoginForm.tsx:32                 │
└──────┴────────────────────────────────────────────────────────┴──────────────────────────────────┘

Flow Diagram:
`handleSubmit()` → `POST /api/auth/login` → `getUserByUsername()` → `checkPassword()` → [2FA? → partial token → `/login/two-factor` → `/api/2fa/verify`] → `saveAuth()` or `createSecureToken()` → `setClientAuthToken()`

Later requests: `checkAuth()` (`lib/auth.ts:71`) reads the bearer token and loads the user. It rejects partial tokens, and it rejects tokens whose `pwd` fingerprint no longer matches the stored password.

Notable Patterns:
├── 🔒 The partial 2FA token cannot be used as a session (`checkAuth` rejects it).
├── 🔒 A password change invalidates old tokens through the `pwd` hash fingerprint.
├── 🔒 Wrong username and wrong password return the same error, `incorrect-username-password`.
├── 💾 With Redis, sessions are server-side. Without it, they are stateless encrypted JWTs.
├── ⚠️ I found no rate limiting or lockout in the login route. Bcrypt is compared synchronously (`compareSync`), which blocks the event loop.
├── ⚠️ An unknown username returns early without a bcrypt compare, so response timing may reveal which usernames exist.
└── ⚠️ Legacy tokens without `pwd` are still accepted.

I did not trace the `/api/2fa/verify` internals or any rate limiting outside this route, such as middleware. I did not run the app.

───────────────────────────────────
📊 Mode: Standard (the keyword "auth" never matched) | Confidence: ~85% | Depth: 5
───────────────────────────────────

All the file paths cited above exist, except `src/lib/two-factor/crypto.ts`, which I didn't check. `route.ts` imports it, so it almost certainly exists.

💾 Saved to .sourceatlas/flows/user-login.md