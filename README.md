# 屏幕翻译（iOS）

iPhone 实时屏幕翻译 App：ReplayKit 共享屏幕 → 广播扩展只搬画面帧 → 主 App 用 Vision OCR + 翻译 → 画中画（PiP）镜像窗口把中文按原文位置叠在镜像上；另有「屏幕字幕」大字模式。基于 [91vrvd/qingyi](https://github.com/91vrvd/qingyi)（MIT）精简改造，保留 LICENSE 与署名。

> 当前版本：v0.1.2 (3)。Actions 编译与 IPA 结构检查见 Release；全能签签名及真机功能以用户/白鲸实测为准。

## 包名与标识

| 项目 | 值 |
|---|---|
| 主 App 包名 | `com.wuru.screentranslator` |
| 广播扩展包名 | `com.wuru.screentranslator.broadcast` |
| App Group | `group.816bdd632d906e04.5` |
| 显示名 | 屏幕翻译（广播扩展：屏幕翻译录制） |
| 最低系统 | iOS 26.0（用户 iPhone iOS 27.2.1 可装） |
| 目标数 | 2 个：主 App `Lingjing` + 广播扩展 `LingjingBroadcast`（已删除 qingyi 的 Share/Widget） |
| 架构 | arm64 |

## 下载未签名 IPA

- Release 页面：<https://github.com/wuru960429-art/screen-translator-ios/releases/tag/v0.1.2>
- 主要资产：
  - `ScreenTranslator-0.1.2-unsigned.ipa`
  - `ScreenTranslator-0.1.2-unsigned.ipa.sha256`
  - `IPA_STRUCTURE.md`（IPA 结构检查报告）
  - `build.log`（Actions 编译日志）
- 中文安装步骤（全能签）：[docs/INSTALL_QUANNAENGQIAN.md](docs/INSTALL_QUANNAENGQIAN.md)

## v0.1.2 修复

- 译文只在与 OCR 源帧一致时显示，屏幕变化后不再沿用旧 blocks 或猜测滚动位移。
- 预览、OCR、画面帧和 PiP 渲染器增加超时/背压恢复；轮询由模型自身运行。
- 定位失败时遮住递归镜像；扩展 JPEG 转换限制内存并记录写帧失败。
- Release 版保留滚动诊断日志。App 内「设置 → 隐私与存储 → 诊断日志」可查看帧更新时间/年龄、capture.state、OCR 块数、错误，并复制或分享。

详细说明见 [docs/RELEASE_NOTES.md](docs/RELEASE_NOTES.md)。v0.1.2 的真机效果仍需重新验收。

## 构建原理

`.github/workflows/build-ipa.yml` 在 `macos-26` runner 上：

1. 固定上游 qingyi 提交 `9a4994e1e844e7c03797e8cce24f101be4dac0fb`；
2. 运行 `scripts/prepare.py` 改包名/App Group/中文显示名，移除 Share 和 Widget，再应用 `scripts/v0.1.2-fixes.patch.gz.b64`；
3. `xcodebuild`（`CODE_SIGNING_ALLOWED=NO`）构建 Release App，解析 Google ML Kit Swift Package；
4. 打包 `Payload/Lingjing.app` 为未签名 IPA，`scripts/inspect_ipa.py` 检查结构；
5. 上传到 Release，并把精简改造后的源码提交回仓库。

构建不需要签名证书；全能签签名/安装由用户完成。

## 项目结构

- `iOS/`：Actions 构建后自动提交的精简改造版工程（含 `Lingjing`、`LingjingBroadcast` 两个 target）
- `scripts/prepare.py`：从上游生成精简工程并做完整性校验
- `scripts/v0.1.2-fixes.patch.gz.b64`：帧新鲜度、看门狗、防递归、内存与 Release 诊断修复
- `scripts/inspect_ipa.py`：IPA 结构检查与报告生成
- `docs/INSTALL_QUANNAENGQIAN.md`：全能签安装、使用、证书检查方法
- `docs/ACCEPTANCE.md`：真机验收表
- `docs/RELEASE_NOTES.md`：Release 说明
- `LICENSE` / `NOTICE` / `THIRD_PARTY_NOTICES.md`：许可与第三方组件声明

## 真机验收范围

- v0.1.1 用户已确认共享容器、PiP 和英文 Safari 初始原位翻译可用，也发现滚动残留与重开冻结/递归问题。
- v0.1.2 的全能签签名与安装、打开不闪退、真实英文网页/App、变化后 ≤3 秒更新、≥10 行位置对齐、不挡操作、连续 3 分钟稳定、断网提示等，**全部需要重新真机实测**。模拟器不能替代 ReplayKit 广播与 PiP 真机验证。
- 若卡住，请附「诊断日志」页截图和复制日志，不要只发「不动了」。

## 第三方组件与许可

- 本项目代码来自 91vrvd/qingyi，MIT License，见 `LICENSE`、`NOTICE`。
- 依赖 Google ML Kit（受 Google ML Kit Terms 约束）与 Apache-2.0/Zlib 传递包，详见 `THIRD_PARTY_NOTICES.md`。ML Kit 翻译模型首次使用时从 Google 下载；也可在 App 设置里切换 Apple 设备端翻译。
- 苹果系统框架（ReplayKit、Vision、Translation、AVKit 等）随 iOS 提供。
