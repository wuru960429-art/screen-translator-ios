#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""检查未签名 IPA 的 Payload 结构，并生成中文结构报告。"""
import datetime
import os
import pathlib
import plistlib
import struct
import sys

ROOT = pathlib.Path(".").resolve()
PAYLOAD = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "dist/Payload").resolve()
APP = PAYLOAD / "Lingjing.app"
APP_ID = "com.wuru.screentranslator"
EXT_ID = APP_ID + ".broadcast"
GROUP = "group.816bdd632d906e04.5"
DISPLAY_NAME = "屏幕翻译"
EXT_DISPLAY_NAME = "屏幕翻译录制"
REPORT = ROOT / "dist" / "IPA_STRUCTURE.md"

results = []


def record(ok, name, detail=""):
    results.append((bool(ok), name, detail))
    print(("PASS " if ok else "FAIL ") + name + ((" :: " + detail) if detail else ""))


def read_plist(path):
    with open(path, "rb") as f:
        return plistlib.load(f)


def macho_arch(path):
    try:
        data = pathlib.Path(path).read_bytes()[:32]
    except OSError:
        return "missing"
    if len(data) < 8:
        return "too-small"
    magic_le = struct.unpack("<I", data[:4])[0]
    if magic_le == 0xFEEDFACF:  # MH_MAGIC_64 little endian
        cpu = struct.unpack("<I", data[4:8])[0]
        return {0x0100000C: "arm64", 0x01000007: "x86_64"}.get(cpu, hex(cpu))
    if magic_le == 0xCAFEBABE:
        return "fat"
    return "unknown(" + data[:4].hex() + ")"


def main():
    record(PAYLOAD.is_dir(), "Payload 目录存在", str(PAYLOAD))
    record(APP.is_dir(), "Payload/Lingjing.app 存在", str(APP))

    app_info_path = APP / "Info.plist"
    record(app_info_path.is_file(), "主 App Info.plist 存在")
    app_info = read_plist(app_info_path) if app_info_path.is_file() else {}
    record(app_info.get("CFBundleIdentifier") == APP_ID, "主 App 包名 = " + APP_ID,
           str(app_info.get("CFBundleIdentifier")))
    record(app_info.get("CFBundleDisplayName") == DISPLAY_NAME, "主 App 显示名 = 屏幕翻译",
           str(app_info.get("CFBundleDisplayName")))
    record(app_info.get("MinimumOSVersion") == "26.0", "最低系统版本 = 26.0",
           str(app_info.get("MinimumOSVersion")))
    record("audio" in (app_info.get("UIBackgroundModes") or []), "主 App 后台音频模式已声明",
           str(app_info.get("UIBackgroundModes")))
    record(app_info.get("CFBundleShortVersionString") == os.environ.get("VERSION", "0.1.2"),
           "版本号一致", str(app_info.get("CFBundleShortVersionString")))
    record(app_info.get("CFBundleVersion") == os.environ.get("BUILD_NUMBER", "3"),
           "构建号一致", str(app_info.get("CFBundleVersion")))

    app_exe = APP / app_info.get("CFBundleExecutable", "Lingjing")
    record(app_exe.is_file(), "主 App 可执行文件存在", app_exe.name)
    record(macho_arch(app_exe) == "arm64", "主 App 可执行文件架构 = arm64", macho_arch(app_exe))

    plugins = APP / "PlugIns"
    appex_dirs = sorted(p.name for p in plugins.iterdir() if p.is_dir()) if plugins.is_dir() else []
    record(appex_dirs == ["LingjingBroadcast.appex"], "PlugIns 仅含广播扩展", str(appex_dirs))
    record(not (APP / "PlugIns" / "LingjingShare.appex").exists(), "不存在分享扩展")
    record(not (APP / "PlugIns" / "LingjingWidget.appex").exists(), "不存在小组件")

    ext = APP / "PlugIns" / "LingjingBroadcast.appex"
    ext_info_path = ext / "Info.plist"
    record(ext_info_path.is_file(), "广播扩展 Info.plist 存在")
    ext_info = read_plist(ext_info_path) if ext_info_path.is_file() else {}
    record(ext_info.get("CFBundleIdentifier") == EXT_ID, "广播扩展包名 = " + EXT_ID,
           str(ext_info.get("CFBundleIdentifier")))
    record(ext_info.get("CFBundleDisplayName") == EXT_DISPLAY_NAME, "广播扩展显示名 = 屏幕翻译录制",
           str(ext_info.get("CFBundleDisplayName")))
    ns_ext = ext_info.get("NSExtension", {})
    record(ns_ext.get("NSExtensionPointIdentifier") == "com.apple.broadcast-services-upload",
           "扩展点 = com.apple.broadcast-services-upload",
           str(ns_ext.get("NSExtensionPointIdentifier")))
    record(str(ns_ext.get("NSExtensionPrincipalClass", "")).endswith(".SampleHandler"),
           "扩展主类 = SampleHandler", str(ns_ext.get("NSExtensionPrincipalClass")))
    ext_exe = ext / ext_info.get("CFBundleExecutable", "LingjingBroadcast")
    record(ext_exe.is_file(), "广播扩展可执行文件存在", ext_exe.name)
    record(macho_arch(ext_exe) == "arm64", "广播扩展可执行文件架构 = arm64", macho_arch(ext_exe))

    # 源工程 / entitlements 一致性检查
    ios = ROOT / "iOS"
    ent_main = ios / "Lingjing" / "Lingjing.entitlements"
    ent_ext = ios / "LingjingBroadcast" / "LingjingBroadcast.entitlements"
    for label, path in [("主 App", ent_main), ("广播扩展", ent_ext)]:
        ok = path.is_file() and GROUP in path.read_text(encoding="utf-8")
        record(ok, f"{label} entitlements 声明 App Group", GROUP)
    record(not (ios / "LingjingShare").exists() and not (ios / "LingjingWidget").exists(),
           "工程目录已删除分享扩展和小组件")
    pbx = (ios / "Lingjing.xcodeproj" / "project.pbxproj").read_text(encoding="utf-8")
    record(pbx.count("isa = PBXNativeTarget;") == 2, "工程 target 数 = 2（主 App + 广播扩展）",
           str(pbx.count("isa = PBXNativeTarget;")))
    record("com.liu.lingjing" not in pbx, "工程不含上游旧包名")
    screen = (ios / "Lingjing" / "Screen.swift").read_text(encoding="utf-8")
    handler = (ios / "LingjingBroadcast" / "SampleHandler.swift").read_text(encoding="utf-8")
    record(f'let sharedGroup = "{GROUP}"' in screen, "Screen.swift 使用新 App Group")
    record(f'private let group = "{GROUP}"' in handler, "SampleHandler.swift 使用新 App Group")
    record(f'view.preferredExtension = "{EXT_ID}"' in screen, "广播选择器指向新扩展包名")
    record(not (APP / "_CodeSignature").exists(), "产物未签名（无 _CodeSignature）")

    ok_all = all(ok for ok, _, _ in results)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# 未签名 IPA 结构检查报告",
        "",
        f"- 生成时间（UTC）：{datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S')}",
        f"- 主 App 包名：`{app_info.get('CFBundleIdentifier')}`",
        f"- 广播扩展包名：`{ext_info.get('CFBundleIdentifier')}`",
        f"- 主 App 显示名：{app_info.get('CFBundleDisplayName')}",
        f"- 广播扩展显示名：{ext_info.get('CFBundleDisplayName')}",
        f"- 最低系统：iOS {app_info.get('MinimumOSVersion')}",
        f"- 主 App 版本：{app_info.get('CFBundleShortVersionString')} ({app_info.get('CFBundleVersion')})",
        f"- App Group（entitlements 源文件）：`{GROUP}`",
        f"- 扩展点：`{ns_ext.get('NSExtensionPointIdentifier')}`",
        f"- 主 App 可执行文件架构：{macho_arch(app_exe)}",
        f"- 广播扩展可执行文件架构：{macho_arch(ext_exe)}",
        f"- 签名状态：未签名（CODE_SIGNING_ALLOWED=NO）",
        "",
        "## 逐项检查",
        "",
        "| 结果 | 检查项 | 详情 |",
        "|---|---|---|",
    ]
    for ok, name, detail in results:
        lines.append(f"| {'通过' if ok else '不通过'} | {name} | {detail.replace('|', '/')} |")
    lines += [
        "",
        "## 说明",
        "",
        "- 未签名 IPA 不含嵌入的代码签名与 entitlements 二进制；以上 App Group 检查针对工程 `.entitlements` 源文件，",
        "  签名后实际 entitlement 取决于签名证书/描述文件是否包含 `com.apple.security.application-groups`。",
        "- 全能签签名与真机安装、运行结果不在本报告验证范围内，需用户/白鲸真机实测。",
        "",
    ]
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(("全部检查通过" if ok_all else "存在检查失败") + f"，报告: {REPORT}")
    return 0 if ok_all else 1


if __name__ == "__main__":
    raise SystemExit(main())
