# OneMovies Premiere 独立补丁包（4.10.3.0）

这是给 **已安装的 OneMovies Server 4.10.3.0** 使用的独立补丁包，不包含安装程序。
OneMovies 的内部程序仍基于 Emby Server 4.10.3.0，因此补丁目标是：

```text
/opt/onemovies/system/Emby.Server.Implementations.dll
```

如果你需要直接安装的完整版本，请下载同 Release 中的：

```text
onemovies-server_4.10.3.0+premiere1_amd64.deb
```

## 补丁做了什么

修改 `Emby.Server.Implementations.dll` 中的 IL 返回常量：

- `get_HardwareAccelerationRequiresPremiere`：`true` → `false`
- `get_registered`：缓存记录标记为已注册
- `get_isValid`：授权记录标记为有效

不依赖 license 文件、假授权服务器或 hosts 重定向。

## 使用

需要 root 权限，并且系统已安装 OneMovies Server 4.10.3.0。

```bash
chmod +x apply-patch.sh verify.sh rollback.sh
sudo ./apply-patch.sh
```

脚本会自动：

1. 找到 `/opt/onemovies/system/Emby.Server.Implementations.dll`
2. 检查/安装 Python 依赖 `dnfile`
3. 打补丁并生成 `.orig` 备份
4. 运行只读检查
5. 重启 `onemovies` 服务

也可以手动指定 DLL：

```bash
sudo ./apply-patch.sh /path/to/Emby.Server.Implementations.dll
```

## 验证

```bash
bash verify.sh
```

期望：

```text
HardwareAccelerationRequiresPremiere: false
Web: HTTP 200
```

完整验证还可以在管理员登录后检查：

```text
GET /Plugins/SecurityInfo
{"IsMBSupporter":true}
```

## 回滚

```bash
sudo ./rollback.sh
```

补丁脚本首次修改时会保存：

```text
Emby.Server.Implementations.dll.orig
```

## 升级注意

OneMovies/Emby 升级会覆盖 DLL。升级后重新执行 `sudo ./apply-patch.sh` 即可。

## 边界

- 解锁的是本地 Premiere 判定。
- Emby Connect 云同步、官方 iOS/tvOS 客户端自带校验不保证生效。
- 硬件转码仍需要对应显卡和驱动；无显卡只能软编。
- 本包在 Linux x86_64、OneMovies 4.10.3.0 上实测通过。
