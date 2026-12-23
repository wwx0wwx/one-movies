# 验证记录

## 环境

- 日期：2026-12-23 UTC
- 系统：Ubuntu 26.04 x86_64
- OneMovies Server：`4.10.3.0`
- 底层：Emby Server 4.10.3.0 / .NET 8.0.28

## 包信息

```text
Package: onemovies-server
Version: 4.10.3.0+premiere1
Architecture: amd64
Service: onemovies
Install path: /opt/onemovies
Data path: /var/lib/onemovies
```

## 补丁后 DLL

```text
SHA-256: 97f3127d716f54f654ee12064d6ae8b88226eefde7bf9efda7b788602ad55a84
```

IL 检查：

```text
get_HardwareAccelerationRequiresPremiere = false
get_registered = true
get_isValid = true
```

## 启动验证

从最终 `.deb` 解包，使用 `/opt/onemovies` 路径启动：

```text
GET /System/Info
Version = 4.10.3.0
HardwareAccelerationRequiresPremiere = false
```

管理员认证后：

```text
GET /Plugins/SecurityInfo
HTTP 200
{"IsMBSupporter":true}
```

Web：

```text
GET /
HTTP 200
```

## 说明

- 验证覆盖服务启动、授权接口、硬件转码判定标志和 Web 首页。
- 本机没有可用 GPU，因此没有做真实 VAAPI/NVENC/QSV 转码测试。
- 验证使用的是从最终 `.deb` 解出的文件，确认成品包内容与测试版本一致。
