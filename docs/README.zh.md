# SRecovery — iPhone 恢复与 iOS 诊断

[English](../README.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

SRecovery 是 SalmanTSP 开发的免费 Windows x64 工具，用于分析 iOS 更新错误、Apple/iTunes 和 3uTools 日志、panic-full 日志，以及管理兼容的 IPSW 固件。

主要场景：存储空间不足导致 Cryptex SystemOS 安装失败（错误 -100 / `failed to install splat`）。一个真实的 iPhone 11 案例通过手动命令恢复成功并保留了用户数据，但不能保证其他设备成功。图形界面版本仍处于公开预览阶段。

[下载安装程序](../../../releases)：在 Assets 中选择 `SRecovery_Setup.exe`。需要 Windows 10/11 x64、WebView2、Apple USB 驱动及用于准备恢复引擎的网络连接。

仅凭错误代码不能判断故障原因。恢复前应征得设备所有者同意并检查备份；仍可能发生不可逆的数据丢失。若数据不可替代且没有备份，建议联系专业数据恢复机构。

所有功能免费。[支持项目](https://boosty.to/srecovery/donate)。

界面与自动化：SalmanTSP；原始方法与补丁：Senne / 3SENN；恢复引擎：libimobiledevice。[第三方许可](../THIRD_PARTY_NOTICES.txt)。
