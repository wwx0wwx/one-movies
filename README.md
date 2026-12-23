# Emby Server 4.10.3.0 Premiere 本地解锁版

基于官方 `emby-server-deb_4.10.3.0_amd64.deb` 制作。  
包内 `Emby.Server.Implementations.dll` 已直接打上本地 Premiere 解锁补丁。

## Release 附件

| 文件 | 用途 | SHA-256 |
|---|---|---|
| `emby-server_4.10.3.0+premiere1_amd64.deb` | 完整可安装版本，已集成补丁 | `9d2852981f143e6ca32cddf80f4ecb9ab89a975da640573173d4e0382fbf656f` |
| `emby-premiere-patch-4.10.3.0.tar.gz` | 独立补丁包，给已安装 Emby 4.10.3.0 使用 | `afff983f657dd3350b11c1a594990afd3114e2e6e49b4fb0be99572ee1fc64f2` |
| `README.md` | 使用说明 | 见 `SHA256SUMS` |
| `VERIFICATION.md` | 实测记录 | 见 `SHA256SUMS` |
| `RELEASE_NOTES.md` | 版本说明 | 见 `SHA256SUMS` |
| `SHA256SUMS` | 所有附件的校验和 | — |

## 方式一：安装完整版本

适用于 Debian/Ubuntu x86_64。

```bash
sudo apt install ./emby-server_4.10.3.0+premiere1_amd64.deb
```

安装后启动：

```bash
sudo systemctl enable --now emby-server
sudo systemctl status emby-server
```

浏览器打开：

```text
http://服务器IP:8096
```

首次访问按向导创建管理员账号。

## 方式二：只给已安装的 Emby 打补丁

适用于已经安装官方 Emby Server `4.10.3.0` 的 Linux 服务器。

```bash
tar -xzf emby-premiere-patch-4.10.3.0.tar.gz
cd emby-premiere-patch-4.10.3.0
chmod +x apply-patch.sh verify.sh rollback.sh
sudo ./apply-patch.sh
```

脚本会修改：

```text
/opt/emby-server/system/Emby.Server.Implementations.dll
```

并在首次修改前保存：

```text
/opt/emby-server/system/Emby.Server.Implementations.dll.orig
```

## 验证

```bash
bash verify.sh
```

期望结果：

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
sudo cp -a /opt/emby-server/system/Emby.Server.Implementations.dll.orig \
  /opt/emby-server/system/Emby.Server.Implementations.dll
sudo systemctl restart emby-server
```

独立补丁包：

```bash
sudo ./rollback.sh
```

## 升级注意

Emby 升级会覆盖 DLL。升级后需要重新安装本包，或重新执行独立补丁包里的 `apply-patch.sh`。

## 边界

- 解锁的是本地 Premiere 判定，重点是硬件转码不再要求 Premiere。
- Emby Connect 云同步由官方服务器判定，本地补丁不保证生效。
- 官方 iOS/tvOS 客户端自带校验，纯 Web/局域网访问不受影响。
- 硬件转码仍需要服务器具备对应显卡/驱动；无显卡 VPS 只能软编。
- 完整 `.deb` 适用于 Debian/Ubuntu x86_64。
- 独立补丁包面向已安装的 Linux Emby 4.10.3.0，其他版本请先测试。

## 构建来源

- 官方包：`emby-server-deb_4.10.3.0_amd64.deb`
- 官方包 SHA-256：`cad60b53f6a92a41741c90ad6442004a26e0ff0a7ad42ddf9ec0f789044abe31`
- 补丁后 DLL SHA-256：`97f3127d716f54f654ee12064d6ae8b88226eefde7bf9efda7b788602ad55a84`

Emby 是 Emby LLC 的商标；本包是非官方补丁发行版。
