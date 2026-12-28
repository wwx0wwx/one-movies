# OneMovies Server 4.10.3.0+onemovies5

OneMovies Server is a self-contained media server distribution for Debian/Ubuntu x86_64.
This release is based on the 4.10.3.0 media server core and includes the local compatibility update.

## Release assets

| File | Purpose | SHA-256 |
|---|---|---|
| `onemovies-server_4.10.3.0+onemovies5_amd64.deb` | Complete installable package | `9e2bf0281970177eda1f3a368a4c96c7889e3681044273cfe3bf6adba8da77f1` |
| `onemovies-server-docker-4.10.3.0-onemovies5-amd64.tar.gz` | Docker image (OCI layout) | `4a462f27d125dda8d538047ee54ff95ea83ddbe6fb5aeab976281d4465bd46b5` |
| `DOCKER_README.md` | Docker usage guide | see `SHA256SUMS` |
| `docker-compose.yml` | Docker Compose example | see `SHA256SUMS` |
| `AI_DEPLOY_PROMPT.md` | Ready-to-use prompt for an AI deployment agent | see `SHA256SUMS` |
| `README.md` | Usage guide | see `SHA256SUMS` |
| `VERIFICATION.md` | Verification record | see `SHA256SUMS` |
| `RELEASE_NOTES.md` | Release notes | see `SHA256SUMS` |
| `SHA256SUMS` | Checksums | — |

## Install the complete package

```bash
sudo apt install ./onemovies-server_4.10.3.0+onemovies5_amd64.deb
```

This version is monotonic over both `4.10.3.0+onemovies2` and `0.1.0`.
Start the service:

```bash
sudo systemctl enable --now onemovies
sudo systemctl status onemovies
```

Open:

```text
http://SERVER_IP:8096
```

Create the administrator account in the first-run wizard.

## Paths and service

| Item | Value |
|---|---|
| Install path | `/opt/onemovies` |
| Data path | `/var/lib/onemovies` |
| Config file | `/etc/onemovies.conf` |
| Service | `onemovies` |
| Service user | `onemovies` |
| Launcher | `/opt/onemovies/bin/onemovies` |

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

The public API version remains `4.10.3.0` for client and plugin compatibility.
The local compatibility update is already included in the complete package.
No external account or network service is required for the capability flag.
Premiere capabilities are reported locally as unlocked and the Web dashboard no
longer depends on the neutralized registration service.

This release fixes:

- Debian control archives that could fail installation with an `init.d` directory error.
- Realtime monitoring for libraries created after the server starts.
- The remaining "Get OneMovies Premiere" prompt on an unlocked server.

## Docker install

The Docker image already includes the local compatibility update. No extra update step is required.

Load the image:

```bash
docker load -i onemovies-server-docker-4.10.3.0-onemovies5-amd64.tar.gz
```

Run:

```bash
docker run -d \
  --name onemovies \
  --restart unless-stopped \
  -p 8096:8096 \
  -p 8920:8920 \
  -p 1900:1900/udp \
  -p 7359:7359/udp \
  -v /path/to/onemovies/config:/config \
  onemovies-server:4.10.3.0-onemovies5
```

Open:

```text
http://SERVER_IP:8096
```

For hardware acceleration, add the host graphics devices or run with `--privileged`.
See `DOCKER_README.md` for details.

## Branding and compatibility

- Product and web UI brand: OneMovies.
- Logo source: `assets/logo.svg`.
- Assembly and file names: `OneMovies.*` and `OneMoviesServer`.
- Legacy compatibility facades: `MediaBrowser.*` and `Emby.*` are kept for third-party plugins.
- API routes: `/onemovies/` is primary; `/emby/` remains as a legacy alias.
- API headers: `X-OneMovies-*` is primary; `X-Emby-*` and `X-MediaBrowser-*` remain accepted.
- Languages: Chinese (`zh-CN`, `zh-TW`, `zh-HK`), English (`en-US`, `en-GB`), Japanese (`ja`).
- Connect/Premiere/app-store endpoints are intentionally neutralized (`*.invalid`); local accounts and library features do not depend on them.

## Build

Build scripts, control files, and the logo source are included under `build/` and `assets/`.
See `build/README.md` for the expected layout and build order.

## Notes

- The package is for Debian/Ubuntu x86_64.
- Internal public type names and resource names are kept for plugin compatibility.
- The web interface and API remain compatible with standard media server clients.
- Hardware transcoding still requires the appropriate graphics driver on the host.
- This is an independent distribution; all trademarks belong to their respective owners.
