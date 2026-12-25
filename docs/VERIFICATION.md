# Verification Record

## Environment

- Date: 2026-12-25 UTC
- System: Ubuntu 26.04 x86_64
- OneMovies Server: 4.10.3.0
- Package: `onemovies-server_4.10.3.0+onemovies2_amd64.deb`

## Package

```text
Package: onemovies-server
Version: 4.10.3.0+onemovies2
Architecture: amd64
Service: onemovies
Install path: /opt/onemovies
Data path: /var/lib/onemovies
```

## Method coverage

The final `.deb` was checked with the strict 7-method verifier:

```text
OK: 7 methods verified
```

The previous 3-method package was checked with the same verifier:

```text
FAIL: 4 methods missing or not in constant form
```

## Runtime verification

The final `.deb` was extracted and started with the `/opt/onemovies` layout:

```text
Version = 4.10.3.0
Capability flag = false
Support status = true
Web = HTTP 200
```

## Notes

- Verification covers all 7 target methods, service startup, the capability flag, support status, and the web page.
- No GPU was available on the test host, so hardware transcoding was not exercised.
- The package includes `.orig` backups for all three modified assemblies.
