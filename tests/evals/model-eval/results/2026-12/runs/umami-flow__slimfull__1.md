I traced the user login flow from the login form through the API route to token issuance. All referenced paths exist. This is a read-only trace; I didn't run the app or its tests.

```
User Login
==========
Entry Point: src/app/login/LoginForm.tsx:24  →  POST /api/auth/login

┌──────┬─────────────────────────────────────────────────────┬────────────────────────────────────┐
│ Step │ Operation                                           │ Location                           │
├──────┼─────────────────────────────────────────────────────┼────────────────────────────────────┤
│  1   │ Form submits username and password                  │ login/LoginForm.tsx:22-24          │
│  2   │ Validate the body (auth skipped for this route)     │ api/auth/login/route.ts:15         │
│  3   │ 💾 Look up user (lowercased, not soft-deleted)      │ queries/prisma/user.ts:60          │
│  4   │ 🔒 bcrypt password check                            │ route.ts:25, lib/password.ts:10    │
│  5   │ 2FA check (skipped in CLOUD_MODE)                   │ route.ts:33-50                     │
│  6   │ Issue session token, bound to a hash of password    │ route.ts:51-60                     │
│  7   │ 💾 Load the user's teams and return {token, user}   │ route.ts:62-67                     │
│  8   │ Store token, set user, redirect to return URL or /  │ LoginForm.tsx:32-34                │
└──────┴─────────────────────────────────────────────────────┴────────────────────────────────────┘

Flow Diagram:
LoginForm.handleSubmit → POST /auth/login → getUserByUsername → checkPassword
  ├─ 2FA enabled → partialToken (5m) → /login/two-factor → POST /api/2fa/verify
  │     (rate limit → TOTP or backup code → replay check → full token, verify/route.ts:133-149)
  └─ no 2FA → saveAuth (Redis) or createSecureToken (JWT) → getAllUserTeams → setClientAuthToken → redirect

Notable Patterns:
├── 🔒 The token includes a hash of the password, so changing the password invalidates old tokens (auth.ts:98).
├── 🔒 checkAuth rejects partial 2FA tokens as sessions (auth.ts:83).
├── 💾 With Redis enabled, the token is a key into a stored session (auth.ts:149); otherwise it is a stateless JWT.
├── ⚠️ /auth/login has no rate limiting. Only the 2FA verify step has it.
├── ⚠️ An unknown username skips the bcrypt check, so response timing could reveal whether a username exists.
└── ⚠️ Legacy tokens without a password hash are still accepted (auth.ts:98).

📊 Mode: Standard | Confidence: ~90% | Depth: 5
```

I didn't check whether rate limiting happens somewhere outside these files, such as a reverse proxy.

💾 Saved to .sourceatlas/flows/user-login.md