# Clean source snapshot

This archive has no Git history. Upload the extracted source to a **new, empty** repository; do not mirror or reuse the original checkout's .git directory. Keep the original private. Revoke the former Google/YouTube, OpenRouter and Exa keys with their providers.

Excluded: local .env files, bundled virtual environments, databases, student CSVs, editor state, dependency folders, and build artifacts. The only environment file is .env.example, with blank secret fields. The release copy requires local JWT and staff-init secrets and does not seed demo accounts unless enabled. It contains no license grant; add a license before inviting reuse if that is your intent.

Checks run: original source blobs verified against Git, 26 Python files parsed, frontend dependency install/build and its one Vitest test passed, five focused authentication checks passed (missing JWT secret, password hashing, JWT round trip, registration disabled when not configured, and demo seed refusing missing passwords). Credential-pattern checks and ZIP inspection passed. Full MongoDB-backed startup and paid provider integrations were not tested.
