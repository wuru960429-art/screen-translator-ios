# 屏幕翻译（iOS）

iPhone 实时屏幕翻译 App：ReplayKit 共享屏幕 → 广播扩展只搬画面帧 → 主 App 用 Vision OCR + 翻译 → 画中画（PiP）镜像窗口把中文按原文位置叠在镜像上。基于 [91vrvd/qingyi](https://github.com/91vrvd/qingyi)（MIT）精简改造，保留 LICENSE 与署名。

> 当前版本：v0.1.3 (4)。Actions 编译与 IPA 结构检查见 Release；真机功能以用户/白鲸实测为准。

## 包名与下载

| 项目 | 值 |
|---|---|
| 主 App 包名 | `com.wuru.screentranslator` |
| 广播扩展包名 | `com.wuru.screentranslator.broadcast` |
| App Group | `group.816bdd632d906e04.5` |
| 最低系统 | iOS 26.0 |
| 架构 | arm64，未签名 |

- Release：<https://github.com/wuru960429-art/screen-translator-ios/releases/tag/v0.1.3>
- IPA：`ScreenTranslator-0.1.3-unsigned.ipa`
- 中文安装：[docs/INSTALL_QUANNAENGQIAN.md](docs/INSTALL_QUANNAENGQIAN.md)

## v0.1.3 修复

- 「停止翻译」不再打开系统共享面板：同时结束 PiP 和 ReplayKit 广播，跨启动停止闩锁阻止自动起播。
- 修正 PiP 定位图像 Y 翻转、递归镜像兜底和绿点隐藏状态；重开 PiP 会清理旧 closing 状态。
- 语言可用性按当前翻译引擎计算，不再混用 Apple 与 ML Kit 状态。
- ML Kit 单请求 4 秒超时恢复、每批最多 4 路并发，失败/超时重建 translators。
- OCR 帧仅在写成功后更新时间；诊断页可查看扩展写帧错误。

详细说明见 [docs/RELEASE_NOTES.md](docs/RELEASE_NOTES.md)。v0.1.3 的真机效果仍需重新验收。

## 构建原理

`.github/workflows/build-ipa.yml` 固定 qingyi 提交，运行 `scripts/prepare.py` 精简工程，依次应用 `scripts/v0.1.2-fixes.patch.gz.b64` 和 `scripts/v0.1.3-fixes.patch.gz.b64`，使用 macOS runner + Xcode 26 编译未签名 IPA，检查结构并上传 Release。

## 项目结构

- `iOS/`：精简改造版工程（主 App + 广播扩展）
- `scripts/prepare.py`：上游生成与校验
- `scripts/v0.1.2-fixes.patch.gz.b64`：帧新鲜度、看门狗、诊断修复
- `scripts/v0.1.3-fixes.patch.gz.b64`：停止状态机、语言、定位、ML Kit 与写帧修复
- `scripts/inspect_ipa.py`：IPA 检查
- `docs/`：中文安装、验收和 Release 说明
- `LICENSE` / `NOTICE` / `THIRD_PARTY_NOTICES.md`：许可与第三方声明

## 真机验收范围

v0.1.2 真机发现停止误开面板、自动起播、语言状态混用和递归/定位回归；v0.1.3 已按代码修复，但签名安装、停止是否结束红点和 PiP、重开、实时性、对齐、稳定性及断网提示仍需用户/白鲸真机实测。异常时附「设置 → 隐私与存储 → 诊断日志」截图和复制日志。

## 第三方组件与许可

代码来自 91vrvd/qingyi，MIT License；ML Kit 及传递依赖见 `THIRD_PARTY_NOTICES.md`。
