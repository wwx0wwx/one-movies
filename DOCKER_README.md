# OneMovies Server Docker Guide

## Image

```text
onemovies-server:4.10.3.0-onemovies5
```

Architecture: `linux/amd64`

The image already includes the local compatibility update. No extra update step is required.
The image reports Premiere capabilities as locally unlocked and refreshes
realtime monitors for newly created libraries.

## Load the image

```bash
docker load -i onemovies-server-docker-4.10.3.0-onemovies5-amd64.tar.gz
docker image inspect onemovies-server:4.10.3.0-onemovies5
```

## Run with Docker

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

## Run with Docker Compose

```bash
docker load -i onemovies-server-docker-4.10.3.0-onemovies5-amd64.tar.gz
docker compose up -d
```

The included `docker-compose.yml` maps:

- `8096:8096` for the web interface
- `8920:8920` for optional HTTPS
- `1900:1900/udp` and `7359:7359/udp` for DLNA/SSDP discovery
- `./config:/config` for persistent data
- `./media:/media:ro` for optional media access

## Hardware acceleration

The image includes the standard runtime libraries. The host still needs the appropriate graphics driver.

For Intel/AMD VAAPI, expose the render device:

```bash
docker run -d \
  --name onemovies \
  --restart unless-stopped \
  --device /dev/dri:/dev/dri \
  -p 8096:8096 \
  -v /path/to/onemovies/config:/config \
  onemovies-server:4.10.3.0-onemovies5
```

For NVIDIA, install the NVIDIA container runtime and add `--gpus all`.

Some NAS environments require privileged mode:

```bash
docker run -d --privileged ...
```

The image supports `PUID`, `PGID`, `UMASK`, `IGNORE_VAAPI_ENABLED_FLAG`, and `OCL_ICD_FILENAMES`.
Set `PUID`/`PGID` when the host media/config owner is not UID/GID 2.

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

## Data and backup

Container data is stored in `/config`. Back up the host directory mapped to `/config`.

## Update

```bash
docker rm -f onemovies
docker load -i onemovies-server-docker-4.10.3.0-onemovies5-amd64.tar.gz
docker run -d --name onemovies --restart unless-stopped \
  -p 8096:8096 -p 8920:8920 -p 1900:1900/udp -p 7359:7359/udp \
  -v /path/to/onemovies/config:/config \
  onemovies-server:4.10.3.0-onemovies5
```

## Branding and compatibility

- Product brand: OneMovies.
- Logo source: `assets/logo.svg`.
- Legacy compatibility facades (`MediaBrowser.*`, `Emby.*`) are included for third-party plugins.
- `/emby/` route and `X-Emby-*` / `X-MediaBrowser-*` headers remain accepted as legacy aliases.
- Languages: `zh-CN`, `zh-TW`, `zh-HK`, `en-US`, `en-GB`, `ja`.
- Connect/Premiere/app-store endpoints are intentionally neutralized (`*.invalid`); local accounts and library features do not depend on them.
