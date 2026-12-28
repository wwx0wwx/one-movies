# AI Deployment Prompt

Copy the following prompt to an AI agent:

```text
Install OneMovies Server 4.10.3.0+onemovies5 (compatible core 4.10.3.0) on this Debian/Ubuntu x86_64 host.
Use the local package in this release. Do not search the web.

Steps:
1. Verify the package checksum with SHA256SUMS.
2. Run: sudo apt install -y ./onemovies-server_4.10.3.0+onemovies5_amd64.deb
3. Run: sudo systemctl enable --now onemovies
4. Run: sudo systemctl status onemovies --no-pager
5. Check http://127.0.0.1:8096/System/Info and confirm:
   - Version is 4.10.3.0
   - The capability flag beginning with HardwareAccelerationRequires is false
6. Check that http://127.0.0.1:8096/ returns HTTP 200.

Do not change the internal runtime files manually.
Report the service status, version, capability flag, and web status.
```

## Expected result

```text
Service: active
Version: 4.10.3.0
Capability flag: false
Web: HTTP 200
```

## Docker deployment prompt

```text
Install OneMovies Server 4.10.3.0+onemovies5 with Docker on this linux/amd64 host.
The image already includes the local compatibility update.
Use the local image archive in this release. Do not search the web.

Steps:
1. Verify the image archive checksum with SHA256SUMS.
2. Run: docker load -i onemovies-server-docker-4.10.3.0-onemovies5-amd64.tar.gz
3. Run the container with port 8096 and a persistent /config volume.
4. Check http://127.0.0.1:8096/System/Info and confirm:
   - Version is 4.10.3.0
   - The capability flag beginning with HardwareAccelerationRequires is false
5. Check that http://127.0.0.1:8096/ returns HTTP 200.

Report the container status, version, capability flag, and web status.
```
