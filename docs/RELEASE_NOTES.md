# 屏幕翻译 v0.1.0（未签名 IPA）

基于开源项目 [91vrvd/qingyi](https://github.com/91vrvd/qingyi)（MIT）精简改造的 iPhone 实时屏幕翻译 App。

## 下载与校验

- `ScreenTranslator-0.1.0-unsigned.ipa`：未签名 IPA，供全能签等工具签名安装。
- `ScreenTranslator-0.1.0-unsigned.ipa.sha256`：IPA 的 SHA-256。
- `IPA_STRUCTURE.md`：IPA 结构检查报告（Payload、广播扩展、包名、App Group 等）。
- `build.log`：GitHub Actions 编译日志。

在电脑或手机上核对哈希：

```bash
shasum -a 256 ScreenTranslator-0.1.0-unsigned.ipa
# 手机可用 a-Shell：sha256sum ScreenTranslator-0.1.0-unsigned.ipa
```

## 应用信息

| 项目 | 值 |
|---|---|
| 主 App 包名 | `com.wuru.screentranslator` |
| 广播扩展包名 | `com.wuru.screentranslator.broadcast` |
| App Group | `group.com.wuru.screentranslator` |
| 显示名 | 屏幕翻译（扩展：屏幕翻译录制） |
| 最低系统 | iOS 26.0 |
| 架构 | arm64，未签名 |

## 全能签签名风险（必读）

这个版本包含 ReplayKit 广播扩展和 App Group，需要签名证书/描述文件满足：

1. 主 App 和广播扩展各有匹配显式 Bundle ID 的描述文件（扩展不能用通配 App ID）；
2. 两个描述文件都包含 `com.apple.security.application-groups`，且允许 `group.com.wuru.screentranslator`；
3. 证书的 Team ID 与上述描述文件一致。

**全能签买来的共享证书通常只带通配或固定的描述文件，大概率无法满足以上条件。** 若签名/安装失败或广播扩展无法加载，属于签名权限不匹配，不是 IPA 结构问题；请把报错截图反馈。若这张证书确认带 App Group 且能为两个 Bundle ID 提供描述文件，则可以正常签。

## 安装

详见仓库内 [`docs/INSTALL_QUANNAENGQIAN.md`](https://github.com/wuru960429-art/screen-translator-ios/blob/main/docs/INSTALL_QUANNAENGQIAN.md)。

真机安装、签名和全部运行效果均需用户/白鲸实机验证，本 Release 仅代表 GitHub Actions 编译与 IPA 结构检查通过。
