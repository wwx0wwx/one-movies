# OneMovies Server 4.10.3.0

OneMovies Server 是基于官方 Emby Server `4.10.3.0` 的非官方发行版。  
底层继续使用 Emby 的 DLL、API 和 Web UI，只把对外品牌、包名、服务名和安装路径改为 OneMovies。

## Release 附件

| 文件 | 用途 | SHA-256 |
|---|---|---|
| `onemovies-server_4.10.3.0+premiere1_amd64.deb` | 完整可安装版本，已集成 Premiere 补丁 | `3e6fdc0d6984292d08d08856ac916b88db9dc68ff92ddda07b27eb42ad9ec5b5` |
| `onemovies-premiere-patch-4.10.3.0.tar.gz` | 独立补丁包，给已安装的 OneMovies 4.10.3.0 使用 | `e5ad7ebc7594b0bd33ff044a2efbbecee8e27174013b95a6e3a8d4030f95da15` |
| `README.md` | 使用说明 | 见 `SHA256SUMS` |
| `VERIFICATION.md` | 实测记录 | 见 `SHA256SUMS` |
| `RELEASE_NOTES.md` | 版本说明 | 见 `SHA256SUMS` |
| `SHA256SUMS` | 附件校验和 | — |

## 安装完整版本

适用于 Debian/Ubuntu x86_64。

```bash
sudo apt install ./onemovies-server_4.10.3.0+premiere1_amd64.deb
```

启动服务：

```bash
sudo systemctl enable --now onemovies
sudo systemctl status onemovies
```

浏览器打开：

```text
http://服务器IP:8096
```

首次访问按向导创建管理员账号。

## OneMovies 路径

| 项目 | 路径/名称 |
|---|---|
| 安装目录 | `/opt/onemovies` |
| 数据目录 | `/var/lib/onemovies` |
| 配置文件 | `/etc/onemovies.conf` |
| systemd 服务 | `onemovies` |
| 运行用户 | `onemovies` |
| 启动脚本 | `/opt/onemovies/bin/onemovies` |

包内仍保留 `/opt/onemovies/bin/emby-server` 软链接，方便兼容旧脚本。

## 从 Emby 包迁移

`onemovies-server` 声明了：

```text
Provides: emby-server
Conflicts: emby-server
Replaces: emby-server
```

安装时会替换旧的 `emby-server` 包。安装脚本会在 `/var/lib/onemovies` 不存在时尝试复制 `/var/lib/emby` 的数据。建议安装前先备份：

```bash
sudo tar -czf emby-backup.tgz /var/lib/emby
```

## 独立补丁包

适用于已经安装 OneMovies Server `4.10.3.0` 的 Linux 服务器。

```bash
tar -xzf onemovies-premiere-patch-4.10.3.0.tar.gz
cd onemovies-premiere-patch-4.10.3.0
chmod +x apply-patch.sh verify.sh rollback.sh
sudo ./apply-patch.sh
```

脚本默认修改：

```text
/opt/onemovies/system/Emby.Server.Implementations.dll
```

并在首次修改前保存 `.orig` 备份。

## 验证

```bash
bash verify.sh
```

期望：

```text
HardwareAccelerationRequiresPremiere: false
Web: HTTP 200
```

管理员登录后还可以验证：

```text
GET /Plugins/SecurityInfo
{"IsMBSupporter":true}
```

## 回滚

完整安装版：

```bash
sudo cp -a /opt/onemovies/system/Emby.Server.Implementations.dll.orig \
  /opt/onemovies/system/Emby.Server.Implementations.dll
sudo systemctl restart onemovies
```

独立补丁包：

```bash
sudo ./rollback.sh
```

## 边界

- 内部 DLL、API 字段和 Web UI 仍保留 Emby 命名，这是为了兼容客户端和插件。
- Emby Connect 云同步由官方服务器判定，本地补丁不保证生效。
- 官方 iOS/tvOS 客户端自带校验，纯 Web/局域网访问不受影响。
- 硬件转码仍需要对应显卡/驱动；无显卡 VPS 只能软编。
- 完整 `.deb` 适用于 Debian/Ubuntu x86_64。

## 构建来源

- 官方基础包：`emby-server-deb_4.10.3.0_amd64.deb`
- 官方包 SHA-256：`cad60b53f6a92a41741c90ad6442004a26e0ff0a7ad42ddf9ec0f789044abe31`
- 补丁后 DLL SHA-256：`97f3127d716f54f654ee12064d6ae8b88226eefde7bf9efda7b788602ad55a84`

Emby 是 Emby LLC 的商标。OneMovies 是非官方发行品牌，与 Emby LLC 无隶属关系。
