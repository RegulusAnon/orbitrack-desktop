# Security policy

Security fixes go into the latest release. Please report vulnerabilities **privately** through
https://github.com/RegulusAnon/orbitrack-desktop/security/advisories/new (not in public issues).

Good to know:

- The local server listens on `127.0.0.1` only by default. If you set `api_host = "0.0.0.0"`, also set `admin_token` and restrict access with your firewall.
- Downloads are unsigned; verify them with `SHA256SUMS.txt` from the release, or build from source.
- The app contacts only `celestrak.org` (element sets) and, if you choose those base maps, the configured tile server.
