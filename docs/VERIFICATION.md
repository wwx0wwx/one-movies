# Verification Record

## Environment

- Date: 2026-12-28 UTC
- System: Debian GNU/Linux 12 (bookworm), x86_64
- OneMovies Server: 4.10.3.0+onemovies5
- Debian package: `onemovies-server_4.10.3.0+onemovies5_amd64.deb`

## Package installation

```text
dpkg control archive: plain files only; no init.d directory
dpkg install: successful
systemd unit: enabled
ActiveState=active
SubState=running
MainPID present
Type=exec
Restart=on-failure
UMask=0077
User=onemovies
Group=onemovies
```

## Premiere unlock verification

Authenticated API responses from the installed server:

```text
HardwareAccelerationRequiresPremiere = false
IsMBSupporter = true
Plugins/RegistrationRecords/themes.IsRegistered = true
Plugins/RegistrationRecords/themes.IsValid = true
Plugins/RegistrationRecords/themes.IsTrial = false
Registrations/themes.IsRegistered = true
```

The served Web client contains the local registration completion path and no
longer waits for `mb3admin.onemovies.invalid` during normal dashboard checks.

## Concurrent cold-start transcoding verification

An isolated process repeatedly loaded the original or patched FFmpeg library,
released two threads through a barrier, and constructed the `scale` filter
concurrently:

```text
Original assembly: 30/30 failed
  ArgumentException: An item with the same key has already been added. Key: threads
Patched assembly: 30/30 passed
```

The installed server was then cold-started and sent two simultaneous
downscaling requests before any warm-up transcode. Three independent rounds on
each server produced the following results:

```text
Debian 12 / port 8096, rounds 1-3:
  simultaneous requests: 6/6 HTTP 200
  following requests:    3/3 HTTP 200
  duplicate-key errors:  0

Docker / port 8098, rounds 1-3:
  simultaneous requests: 6/6 HTTP 200
  following requests:    3/3 HTTP 200
  duplicate-key errors:  0
```

The returned H.264 streams had the requested downscaled dimensions, and the
FFmpeg logs contained `filter_complex` commands with `scale@f1`.

## Library monitor verification

The monitor delay was set to 10 seconds through `System/Configuration`.

```text
Fresh home-video library:
  initial file: recognized
  added file: recognized after 10.11 seconds
  removed file: removed after 10.11 seconds

Fresh movie library:
  initial file: recognized
  added file: recognized after 10.11 seconds
  removed file: removed after 10.11 seconds
```

The server was not restarted between library creation and the add/remove
checks. Logs record a new `FileSystemWatcher` for each physical library folder.
The same add/remove check was repeated after the v5 update without a restart:
the added sample was visible after 12 seconds and absent after removal.

## Branding verification

```text
/home/logo_a.svg
/opt/onemovies/system/dashboard-ui/images/onemovies-logo.svg
6b1133b6a01bf10f69cdcc907412635dc9aa90b232655cc6b1863d999e49f281
```

The installed file has the same SHA-256 value as `/home/logo_a.svg`.

## Docker verification

```text
Image: onemovies-server:4.10.3.0-onemovies5
Architecture: amd64
Status: running
Health: healthy
WorkingDir: /
Version: 4.10.3.0
IsMBSupporter: true
HardwareAccelerationRequiresPremiere: false
/emby/: HTTP 302 -> 200
/onemovies/: HTTP 302 -> 200
Supported cultures: zh-CN, zh-TW, zh-HK, en-GB, en-US, ja
Plugin registration: IsRegistered=true, IsValid=true, IsTrial=false
Cold-start transcoding: 9/9 HTTP 200 across three restart rounds
```

## Notes

- Public type namespaces and resource names remain unchanged for plugin
  compatibility.
- Hardware transcoding requires a suitable host GPU and driver and was not part
  of these three regression checks.
