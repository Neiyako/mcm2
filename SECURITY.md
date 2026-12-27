# Security Policy

## Scope

MCM 2.0 is a local research toolkit and MCP server. It does not listen on a network port by default (stdio transport); it does not accept remote HTTP connections.

## Data access

- `mcm2_audit_csv`, `mcm2_fit_regression` and `mcm2_paper_audit` only read paths inside allowed roots.
- Default allowed roots: current working directory, the repository root, and `~/.openclaw/workspace`.
- Override with `MCM2_ALLOWED_ROOTS=/path/a:/path/b`. Do not add `/` or your entire home directory unless required.
- The server never writes files; it has no shell tool and no network tool.

## Secrets

- Never put API keys, tokens, passwords, private keys, or private data in this repository or in MCP tool arguments.
- `history/`, raw stress-test CSVs and parquet files are git-ignored; they are not part of the published repo.
- Environment snapshots record package versions and git status only.

## Reporting

Open a private security advisory on GitHub or contact the repository owner. Do not include sensitive data in a public issue.
