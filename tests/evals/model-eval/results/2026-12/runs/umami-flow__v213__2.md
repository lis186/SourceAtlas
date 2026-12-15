User Login
===========

Entry Point: `src/app/login/LoginForm.tsx:24` (`handleSubmit`), which calls `POST /api/auth/login` at `src/app/api/auth/login/route.ts:14`.

I read `route.ts`, `LoginForm.tsx` and `useLoginQuery.ts` in full. For `password.ts`, `auth.ts`, `client.ts` and `user.ts` I only grepped the relevant functions. I didn't open `LoginTwoFactorPage.tsx`, so the 2FA verification step is not traced. I also didn't run the path and method existence checks the skill asks for.

```
┌──────┬──────────────────────────────────────────────────────┬────────────────────────────────────┐
│ Step │ Operation                                            │ Location                           │
├──────┼──────────────────────────────────────────────────────┼────────────────────────────────────┤
│  1   │ Form submit via useUpdateQuery('/auth/login')        │ LoginForm.tsx:22-25                │
│  2   │ parseRequest validates body with zod (skipAuth)      │ route.ts:15, schema.ts             │
│  3   │ getUserByUsername (lowercased, includes password)    │ route.ts:23, queries/prisma/user.ts:60 │
│  4   │ checkPassword; failure returns 401                   │ route.ts:25-27                     │
│  5   │ Look up 2FA record (skipped in CLOUD_MODE)           │ route.ts:33-35                     │
│  6   │ 2FA enabled: return 5-minute partial token           │ route.ts:37-49                     │
│  7   │ Bind token to the password hash via hash(user.password) │ route.ts:52                     │
│  8   │ Redis: saveAuth(); otherwise createSecureToken       │ route.ts:56-60, lib/auth.ts:149    │
│  9   │ getAllUserTeams, respond with {token, user}          │ route.ts:62-67                     │
│  10  │ Store token, setUser, redirect to return URL or "/"  │ LoginForm.tsx:32-34, lib/client.ts:8 │
└──────┴──────────────────────────────────────────────────────┴────────────────────────────────────┘
```

Flow Diagram:
`LoginForm.handleSubmit()` → `POST /auth/login` → `getUserByUsername()` → `checkPassword()` → (2FA check) → `saveAuth()` or `createSecureToken()` → `getAllUserTeams()` → `setClientAuthToken()` / `setUser()` → `router.push()`

2FA branch: when `requiresTwoFactor` is true, the client stores `partialToken` in `sessionStorage` under `umami.partial-token`. It then redirects to `/login/two-factor` (`LoginForm.tsx:27-30`).

Session rehydration: `useLoginQuery` calls `POST /auth/verify` and sets the user (`useLoginQuery.ts:13`).

Notable Patterns:
- 🔒 An unknown user and a wrong password return the same 401 `incorrect-username-password`, so usernames can't be enumerated.
- 🔒 The token includes `pwd` (the hashed password), so a password change invalidates old tokens (`route.ts:51-52`).
- 🔒 2FA is skipped entirely in `CLOUD_MODE`, and a misconfigured 2FA setup returns 503.
- 💾 Redis-backed sessions are optional. Without Redis the token is a self-contained signed token.
- ⚠️ I found no rate limiting or lockout in this route.
- ⚠️ The auth token is kept in client storage (`AUTH_TOKEN = 'umami.auth'`, `lib/constants.ts:2`), which is exposed to XSS. I didn't confirm whether it is `localStorage`.

📊 Mode: Standard | Confidence: ~85% | Depth: 5

💾 Saved to `.sourceatlas/flows/user-login.md`