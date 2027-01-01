# Security Policy

## Supported Versions

Lowpress is in beta and active development. If a
vulnerability affects an older release, upgrade first.

## Reporting a Vulnerability

Please **do not** open a public issue for security reports. Use GitHub's
private vulnerability reporting:

https://github.com/brennanbrown/lowpress/security/advisories/new

or email the maintainer via <mail@brennanbrown.ca>

Lowpress processes untrusted Markdown through `lowdown`, generates TLS
certificates via `openssl`, and shells out for packing. Reports about
injection, path traversal in templates/assets, or subprocess handling
are especially welcome. You'll get a response within a few days.
