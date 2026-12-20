# 屏幕翻译 v0.1.2（未签名 IPA）

基于开源项目 [91vrvd/qingyi](https://github.com/91vrvd/qingyi)（MIT）精简改造的 iPhone 实时屏幕翻译 App。

## 下载与校验

- `ScreenTranslator-0.1.2-unsigned.ipa`：未签名 IPA，供全能签等工具签名安装。
- `ScreenTranslator-0.1.2-unsigned.ipa.sha256`：IPA 的 SHA-256。
- `IPA_STRUCTURE.md`：IPA 结构检查报告（Payload、广播扩展、包名、App Group 等）。
- `build.log`：GitHub Actions 编译日志。

在电脑或手机上核对哈希：

```bash
shasum -a 256 ScreenTranslator-0.1.2-unsigned.ipa
# 手机可用 a-Shell：sha256sum ScreenTranslator-0.1.2-unsigned.ipa
```

## 应用信息

| 项目 | 值 |
|---|---|
| 主 App 包名 | `com.wuru.screentranslator` |
| 广播扩展包名 | `com.wuru.screentranslator.broadcast` |
| App Group | `group.816bdd632d906e04.5` |
| 显示名 | 屏幕翻译（扩展：屏幕翻译录制） |
| 版本 | 0.1.2 (3) |
| 最低系统 | iOS 26.0 |
| 架构 | arm64，未签名 |

## 本版变更

针对 v0.1.1 真机反馈的「滚动后旧译文残留」「重开后画面冻结、递归镜像、定位绿点不消失」：

1. **旧译文新鲜度门槛**：只有当前预览与产生这些文字块的 OCR 帧签名一致才显示译文；不再把未知的滚动估计当成 0，也不再猜测旧译文的滚动位置。识别期间先显示原文，等新 OCR/翻译结果。
2. **超时自恢复**：模型自身持续轮询，不依赖页面 Timer；预览读取或 OCR 超过 4 秒会取消旧任务并重试最新帧，画面超过 4 秒不更新会清空旧译文、重置识别和渲染。广播扩展若已被系统杀死，App 无法代替用户重新确认系统广播，会明确提示重新开始屏幕共享。
3. **渲染器背压恢复**：PiP 渲染器连续 0.75 秒拒收新帧时，清掉积压/冻结帧并重送当前帧。
4. **防递归定位**：放宽绿色定位点经过 JPEG/缩放后的识别条件，允许三角定位；定位区域丢失时先显示定位占位，不再把小窗自己的递归镜像送回去。
5. **扩展内存与写帧诊断**：JPEG 转换包在每次采样的 autoreleasepool 中，OCR 帧最长边从 1800 降为 1440；记录写帧数量与 JPEG 失败。
6. **Release 诊断日志**：设置 → 隐私与存储 → 诊断日志，可查看两个帧文件的最后更新时间/年龄、capture.state、OCR 块数与耗时、PiP/渲染器状态、最近错误，并一键复制或分享滚动日志。日志不记录识别出的屏幕文字或译文。

Bundle ID 与 App Group 不变。

## 已验证与未验证

- v0.1.1 已由用户真机确认：共享容器恢复、PiP 可弹出、英文 Safari 页面可原位翻译；同时发现滚动后旧译文残留及重开后的冻结/递归问题。
- 本 Release 的 GitHub Actions 编译和 IPA 结构检查结果见随附日志与报告。
- **v0.1.2 的全能签签名、安装及上述真机问题是否解决，仍需用户/白鲸重新实测。** 本 Release 不声称 3 秒更新、≥10 行对齐或 3 分钟稳定已通过真机验收。

## 安装

详见仓库内 [`docs/INSTALL_QUANNAENGQIAN.md`](https://github.com/wuru960429-art/screen-translator-ios/blob/main/docs/INSTALL_QUANNAENGQIAN.md)。安装后如仍卡住，请打开「设置 → 隐私与存储 → 诊断日志」，截取实时状态并复制/分享日志。
