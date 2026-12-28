# Release Notes

## OneMovies Server 4.10.3.0+onemovies5

Tag: `v4.10.3.0-onemovies5`

### Fixes

- Video-filter option setup now clones each filter's shared definition list
  before adding common options. Concurrent first use of the `scale` filter can
  no longer add `threads` twice or permanently corrupt later transcode
  requests with an HTTP 500.

### Verified behavior

- Process-level cold-start reproducer: the original assembly reproduced
  `An item with the same key has already been added. Key: threads` in 30 of
  30 runs; the patched assembly passed 30 of 30 runs.
- Three cold-start rounds on each of the installed Debian and Docker test
  servers returned HTTP 200 for both simultaneous requests and the following
  request.
- Debian and Docker installations remain healthy, and the packaging, library
  monitor, and Premiere-unlock fixes from `onemovies4` remain effective.
- OneMovies logo still matches `/home/logo_a.svg` byte for byte.

### Assets

- `onemovies-server_4.10.3.0+onemovies5_amd64.deb`
- `onemovies-server-docker-4.10.3.0-onemovies5-amd64.tar.gz`
- `DOCKER_README.md`
- `docker-compose.yml`
- `AI_DEPLOY_PROMPT.md`
- `README.md`
- `VERIFICATION.md`
- `RELEASE_NOTES.md`
- `SHA256SUMS`

## OneMovies Server 4.10.3.0+onemovies4

Tag: `v4.10.3.0-onemovies4`

### Fixes

- Debian packaging no longer copies the data-area `init.d` directory into the
  package control archive, fixing installation on dpkg 1.22.22.
- Newly created libraries now register their physical folders with the
  realtime file-system watcher without requiring a server restart.
- Premiere capability checks now report a locally unlocked state instead of
  waiting for the neutralized `mb3admin.onemovies.invalid` service.
- The Web dashboard completes device registration locally, removing the
  remaining **Get OneMovies Premiere** prompt on unlocked servers.

### Verified behavior

- Real Debian package installation on Debian 12 with systemd: active/running.
- Fresh movie and home-video libraries: initial scan succeeds.
- Added and removed media files are reflected after the configured 10-second
  monitor delay, with no restart.
- `IsMBSupporter`, `IsRegistered`, and `IsValid` are all `true`.
- `HardwareAccelerationRequiresPremiere` is `false`.
- Docker image loads, starts with working directory `/`, and reports `healthy`.
- OneMovies logo matches `/home/logo_a.svg` byte for byte.

### Assets

- `onemovies-server_4.10.3.0+onemovies4_amd64.deb`
- `onemovies-server-docker-4.10.3.0-onemovies4-amd64.tar.gz`
- `DOCKER_README.md`
- `docker-compose.yml`
- `AI_DEPLOY_PROMPT.md`
- `README.md`
- `VERIFICATION.md`
- `RELEASE_NOTES.md`
- `SHA256SUMS`
