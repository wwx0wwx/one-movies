# Release Notes

## Emby Server 4.10.3.0 + Premiere patch

Tag: `v4.10.3.0-premiere1`

### 内容

- 官方 Emby Server `4.10.3.0` Debian/Ubuntu amd64 安装包。
- 直接修改 `Emby.Server.Implementations.dll` 的本地 Premiere 补丁。
- 修复 tiny 方法 `get_registered` 的补丁写法，避免 `/Plugins/SecurityInfo` 触发 CLR `invalid program`。
- 独立补丁包，可用于已经安装官方 Emby `4.10.3.0` 的 Linux 服务器。

### 实测结果

- `HardwareAccelerationRequiresPremiere = false`
- `/Plugins/SecurityInfo` HTTP 200，`IsMBSupporter = true`
- Web 首页 HTTP 200
- 服务正常启动

### 附件

- `emby-server_4.10.3.0+premiere1_amd64.deb`
- `emby-premiere-patch-4.10.3.0.tar.gz`
- `README.md`
- `VERIFICATION.md`
- `RELEASE_NOTES.md`
- `SHA256SUMS`
