# 验证记录

## 环境

- 日期：2026-12-23 UTC
- 系统：Ubuntu 26.04 x86_64
- Emby Server：`4.10.3.0`
- 运行时：.NET 8.0.28

## 官方包

```text
文件：emby-server-deb_4.10.3.0_amd64.deb
SHA-256：cad60b53f6a92a41741c90ad6442004a26e0ff0a7ad42ddf9ec0f789044abe31
```

## 补丁后 DLL

```text
SHA-256：97f3127d716f54f654ee12064d6ae8b88226eefde7bf9efda7b788602ad55a84
```

IL 检查结果：

```text
get_HardwareAccelerationRequiresPremiere = false
get_registered = true
get_isValid = true
```

## 接口验证

使用独立 programdata 启动补丁版服务，未修改系统安装：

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
- 本机没有可用 GPU，因此没有做真实 VAAPI/NVENC/QSV 转码测试；硬件转码仍需目标服务器配置驱动。
- 验证使用的是从最终 `.deb` 中解出的文件，确认成品包内容与测试版本一致。
