# Release Notes

## OneMovies Server 4.10.3.0

Tag: `v4.10.3.0-onemovies1`

### 品牌与安装层

- 对外品牌改为 OneMovies。
- Debian 包名：`onemovies-server`。
- systemd 服务名：`onemovies`。
- 安装目录：`/opt/onemovies`。
- 数据目录：`/var/lib/onemovies`。
- 运行用户：`onemovies`。
- 配置文件：`/etc/onemovies.conf`。
- 保留 `bin/emby-server` 兼容软链接。

### 程序层

- 底层仍是 Emby Server `4.10.3.0`。
- 保留 `Emby.*.dll`、`EmbyServer` 和 `X-Emby-*` API，确保客户端和插件兼容。
- 已应用本地 Premiere DLL 补丁。

### 实测结果

- `HardwareAccelerationRequiresPremiere = false`
- `/Plugins/SecurityInfo` HTTP 200，`IsMBSupporter = true`
- Web 首页 HTTP 200
- 服务正常启动

### 附件

- `onemovies-server_4.10.3.0+premiere1_amd64.deb`
- `onemovies-premiere-patch-4.10.3.0.tar.gz`
- `README.md`
- `VERIFICATION.md`
- `RELEASE_NOTES.md`
- `SHA256SUMS`
