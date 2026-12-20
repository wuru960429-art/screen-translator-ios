# 屏幕翻译 v0.1.1（未签名 IPA）

基于开源项目 [91vrvd/qingyi](https://github.com/91vrvd/qingyi)（MIT）精简改造的 iPhone 实时屏幕翻译 App。

## 下载与校验

- `ScreenTranslator-0.1.1-unsigned.ipa`：未签名 IPA，供全能签等工具签名安装。
- `ScreenTranslator-0.1.1-unsigned.ipa.sha256`：IPA 的 SHA-256。
- `IPA_STRUCTURE.md`：IPA 结构检查报告（Payload、广播扩展、包名、App Group 等）。
- `build.log`：GitHub Actions 编译日志。

在电脑或手机上核对哈希：

```bash
shasum -a 256 ScreenTranslator-0.1.1-unsigned.ipa
# 手机可用 a-Shell：sha256sum ScreenTranslator-0.1.1-unsigned.ipa
```

## 应用信息

| 项目 | 值 |
|---|---|
| 主 App 包名 | `com.wuru.screentranslator` |
| 广播扩展包名 | `com.wuru.screentranslator.broadcast` |
| App Group | `group.816bdd632d906e04.5` |
| 显示名 | 屏幕翻译（扩展：屏幕翻译录制） |
| 最低系统 | iOS 26.0 |
| 架构 | arm64，未签名 |

## 本版变更

v0.1.1 仅调整 App Group 以匹配用户全能签共享证书实际下发的组名，版本号 0.1.1、构建号 2；Bundle ID 与其他功能不变。

v0.1.0 真机反馈：全能签签名后，主 App 和广播扩展均获得 `group.816bdd632d906e04.1`～`.5` 五个组，因此本版统一使用 `group.816bdd632d906e04.5`。签名后的实际组名仍以全能签处理结果为准。

本版继续沿用 v0.1.0 的 Bundle ID。用户已实测 v0.1.0 可被这张共享证书签名、安装、打开，且系统可注册广播扩展；v0.1.1 只把代码读取的 App Group 改为证书实际下发的 `group.816bdd632d906e04.5`。v0.1.1 的真机结果仍需重新实测。

## 安装

详见仓库内 [`docs/INSTALL_QUANNAENGQIAN.md`](https://github.com/wuru960429-art/screen-translator-ios/blob/main/docs/INSTALL_QUANNAENGQIAN.md)。

真机安装、签名和全部运行效果均需用户/白鲸实机验证，本 Release 仅代表 GitHub Actions 编译与 IPA 结构检查通过。
