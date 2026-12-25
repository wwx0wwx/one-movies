# OneMovies Server 4.10.3.0 — Expanded Compatibility Update

OneMovies Server is a self-contained media server distribution based on the official 4.10.3.0 release.
This release applies the expanded 7-method compatibility update across three runtime assemblies.

## Release assets

| File | Purpose | SHA-256 |
|---|---|---|
| `onemovies-server_4.10.3.0+onemovies2_amd64.deb` | Complete installable package | `9df49d1c11c3ad823e2a7fdeacc5ac6f1590c5514e1a2654ad58307e121f30a1` |
| `onemovies-compatibility-update-4.10.3.0.tar.gz` | Standalone update for an installed 4.10.3.0 server | `f1a2515a1dbf40a63ac61d85180f6b4cc11c2d82aa300f09f6895c57fd07c11d` |
| `README.md` | Usage guide | see `SHA256SUMS` |
| `VERIFICATION.md` | Verification record | see `SHA256SUMS` |
| `RELEASE_NOTES.md` | Release notes | see `SHA256SUMS` |
| `SHA256SUMS` | Checksums | — |

## Install the complete package

```bash
sudo apt install ./onemovies-server_4.10.3.0+onemovies2_amd64.deb
```

Start the service:

```bash
sudo systemctl enable --now onemovies
sudo systemctl status onemovies
```

Open:

```text
http://SERVER_IP:8096
```

## Paths and service

| Item | Value |
|---|---|
| Install path | `/opt/onemovies` |
| Data path | `/var/lib/onemovies` |
| Config file | `/etc/onemovies.conf` |
| Service | `onemovies` |
| Service user | `onemovies` |
| Launcher | `/opt/onemovies/bin/onemovies` |

## Expanded update coverage

The update covers 7 methods across 3 assemblies:

- `Emby.Server.Implementations.dll`
  - `ApplicationHost::get_HardwareAccelerationRequiresPremiere` → `false`
  - `RegRecord::get_registered` → `true`
  - `RegRecord::get_isValid` → `true`
  - `AppStoreRegRecord::get_registered` → `true`
- `Emby.Server.MediaEncoding.dll`
  - `ToneMapOptions::get_FeatureRequiresPremiere` → `false`
- `Emby.Server.CinemaMode.dll`
  - `Emby.Security.RegRecord::get_registered` → `true`
  - `Emby.Security.RegRecord::get_isValid` → `true`

## Verify

```bash
curl -fsS http://127.0.0.1:8096/System/Info
curl -fsSL -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8096/
```

Expected:

```text
Version: 4.10.3.0
Capability flag: false
Web: 200
```

The complete package already includes the expanded update.

## Standalone update

Use this when OneMovies Server 4.10.3.0 is already installed:

```bash
tar -xzf onemovies-compatibility-update-4.10.3.0.tar.gz
cd onemovies-compatibility-update-4.10.3.0
chmod +x apply-update.sh verify.sh rollback.sh
sudo ./apply-update.sh
bash verify.sh
```

The update package includes its own Python dependencies and works offline.

## Rollback

```bash
sudo ./rollback.sh
```

## Notes

- The package is for Debian/Ubuntu x86_64.
- Internal runtime component names are kept for compatibility.
- After a future server or plugin upgrade, rerun `apply-update.sh`.
- Hardware transcoding still requires the appropriate graphics driver on the host.
