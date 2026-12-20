# 屏幕翻译 v0.1.3（未签名 IPA）

基于 [91vrvd/qingyi](https://github.com/91vrvd/qingyi)（MIT）的 iPhone 实时屏幕翻译精简改造版。

## 下载与校验

- `ScreenTranslator-0.1.3-unsigned.ipa`：未签名 IPA，供全能签签名安装。
- `ScreenTranslator-0.1.3-unsigned.ipa.sha256`：SHA-256 校验文件。
- `IPA_STRUCTURE.md`：IPA 结构检查报告。
- `build.log`：GitHub Actions 编译日志。

```bash
shasum -a 256 ScreenTranslator-0.1.3-unsigned.ipa
```

## 应用信息

| 项目 | 值 |
|---|---|
| 主 App 包名 | `com.wuru.screentranslator` |
| 广播扩展包名 | `com.wuru.screentranslator.broadcast` |
| App Group | `group.816bdd632d906e04.5` |
| 版本 | 0.1.3 (4) |
| 最低系统 | iOS 26.0 |
| 架构 | arm64，未签名 |

## 本版修复

1. **真正停止翻译**：旧「停止翻译」只是增加 `pickerTrigger`，实际再次打开系统共享面板。现统一调用 `stopSession()`：写 `voice.stop` 与 `capture.state=stopped`、关闭 PiP、清理识别/翻译状态；扩展独立停止监听调用 `finishBroadcastWithError`。
2. **停止后不再自动起播**：跨启动保存 `screenUserStopped` 闩锁；旧 `running` 状态或旧帧不能绕过它，只有用户明确再次点「开启翻译」才解锁并清旧停止文件。
3. **画中画重开**：`start()` 现在清理 `closing` 和旧 stop task；重开通过 `beginSession + start` 重置启动状态。
4. **语言可用性**：语言选择器按当前引擎判断，不再把 Apple Translation 的「不可用」错标到已就绪的 ML Kit 语言。
5. **递归/遮罩坐标**：修正直接 `CGContext.draw` 默认 Y 翻转与检测器 top-left 假设的冲突；定位为空时无条件遮住递归镜像，不再依赖 `isActuallyActive`。
6. **绿点与耗电**：绘制真正受 `showsLocatorMarks` 控制；连续两帧定位稳定后隐藏，移动时重新显示。
7. **ML Kit 悬挂与并发**：每路请求 4 秒必恢复 continuation，迟到回调忽略；每批最多 4 路并发，失败/超时清空重建 translators；翻译 progress 也刷新 watchdog 时间。
8. **OCR 写帧新鲜度**：只有 JPEG 写成功才更新发送时间；主 App 单列 OCR 帧超时，诊断页显示扩展写帧错误。

详细真机验收步骤见 `docs/ACCEPTANCE.md`，安装步骤见 `docs/INSTALL_QUANNAENGQIAN.md`。

## 验证范围

- Release 的 Actions 编译与 IPA 结构检查见随附日志和报告。
- **v0.1.3 的签名、安装、停止是否结束系统红点和 PiP、重开、递归是否消失、翻译实时性与稳定性，均需用户/白鲸真机重新验收。** 不把源码检查或模拟器结果冒充真机通过。
- 若仍异常，请附「设置 → 隐私与存储 → 诊断日志」截图与复制日志。
