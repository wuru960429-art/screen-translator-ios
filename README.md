# 屏幕翻译（iOS）

iPhone 实时屏幕翻译 App：ReplayKit 共享屏幕 → 广播扩展只搬画面帧 → 主 App 用 Vision OCR + 翻译 → 画中画（PiP）镜像窗口把中文按原文位置叠在镜像上；另有「屏幕字幕」大字模式。基于 [91vrvd/qingyi](https://github.com/91vrvd/qingyi)（MIT）精简改造，保留 LICENSE 与署名。

> 状态：由 GitHub Actions 在 macOS runner 自动编译未签名 IPA；**全能签签名、真机安装与运行效果未验**，详见下方验收说明。

## 包名与标识

| 项目 | 值 |
|---|---|
| 主 App 包名 | `com.wuru.screentranslator` |
| 广播扩展包名 | `com.wuru.screentranslator.broadcast` |
| App Group | `group.com.wuru.screentranslator` |
| 显示名 | 屏幕翻译（广播扩展：屏幕翻译录制） |
| 最低系统 | iOS 26.0（用户 iPhone iOS 27.2.1 可装） |
| 目标数 | 2 个：主 App `Lingjing` + 广播扩展 `LingjingBroadcast`（已删除 qingyi 的 Share/Widget） |
| 架构 | arm64 |

## 下载未签名 IPA

- Release 页面：<https://github.com/wuru960429-art/screen-translator-ios/releases/tag/v0.1.0>
- 主要资产：
  - `ScreenTranslator-0.1.0-unsigned.ipa`
  - `ScreenTranslator-0.1.0-unsigned.ipa.sha256`
  - `IPA_STRUCTURE.md`（IPA 结构检查报告）
  - `build.log`（Actions 编译日志）
- 中文安装步骤（全能签）：[docs/INSTALL_QUANNAENGQIAN.md](docs/INSTALL_QUANNAENGQIAN.md)

## 构建原理

`.github/workflows/build-ipa.yml` 在 `macos-26` runner 上：

1. 固定上游 qingyi 提交 `9a4994e1e844e7c03797e8cce24f101be4dac0fb`；
2. 运行 `scripts/prepare.py` 改包名/App Group/中文显示名，并移除 Share 和 Widget；
3. `xcodebuild`（`CODE_SIGNING_ALLOWED=NO`）构建 Release App，解析 Google ML Kit Swift Package；
4. 打包 `Payload/Lingjing.app` 为未签名 IPA，`scripts/inspect_ipa.py` 检查结构；
5. 上传到 Release，并把精简改造后的源码提交回仓库。

构建不需要签名证书；全能签签名/安装由用户完成。

## 项目结构

- `iOS/`：Actions 构建后自动提交的精简改造版工程（含 `Lingjing`、`LingjingBroadcast` 两个 target）
- `scripts/prepare.py`：从上游生成精简工程并做完整性校验
- `scripts/inspect_ipa.py`：IPA 结构检查与报告生成
- `docs/INSTALL_QUANNAENGQIAN.md`：全能签安装、使用、证书检查方法
- `docs/RELEASE_NOTES.md`：Release 说明
- `LICENSE` / `NOTICE` / `THIRD_PARTY_NOTICES.md`：许可与第三方组件声明

## 全能签签名风险（重要）

本 App 需要：

1. 主 App 与广播扩展（`com.wuru.screentranslator.broadcast`）各自匹配的**显式 App ID 描述文件**（扩展不能使用通配描述文件）；
2. 两个描述文件均包含 `com.apple.security.application-groups` 并允许 `group.com.wuru.screentranslator`；
3. 同一 Team ID。

**买来的全能签共享证书通常只带通配或固定描述文件，大概率签不过实时版**；签不过的表现是安装报错、App 闪退或广播扩展无法加载/小窗无译文。检查证书描述文件的方法见安装文档第二节。

## 真机验收范围

- 本仓库已验：GitHub Actions 编译成功、IPA 结构检查（见 `IPA_STRUCTURE.md`）、包名/App Group 字符串一致。
- 未验（只能用户/白鲸真机确认）：全能签签名与安装、打开不闪退、系统广播面板选扩展、画中画镜像位置对齐、英文网页/英文 App 真实内容、内容变化后的实时更新、不挡操作、连续 3 分钟稳定、断网提示、全中文界面截图等。iOS 模拟器不支持 ReplayKit 广播与画中画，不能替代真机。

## 第三方组件与许可

- 本项目代码来自 91vrvd/qingyi，MIT License，见 `LICENSE`、`NOTICE`。
- 依赖 Google ML Kit（`MLKitTranslate`、`MLKitBarcodeScanning` 等，受 Google ML Kit Terms 约束）与 Apache-2.0/Zlib 传递包，详见 `THIRD_PARTY_NOTICES.md`。ML Kit 翻译模型首次使用时从 Google 下载；也可在 App 设置里切换 Apple 设备端翻译。
- 苹果系统框架（ReplayKit、Vision、Translation、AVKit 等）随 iOS 提供。
