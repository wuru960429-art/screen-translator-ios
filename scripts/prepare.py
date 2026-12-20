#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从上游 qingyi 源码生成精简改造后的工程（主 App + 广播扩展）。

用法: python3 scripts/prepare.py <上游源码目录>
改造内容:
- 删除 LingjingShare / LingjingWidget 两个 target 及目录
- 主包名 com.liu.lingjing.translate -> com.wuru.screentranslator
- App Group group.com.liu.lingjing.translate -> group.816bdd632d906e04.5
- 广播扩展 preferredExtension -> com.wuru.screentranslator.broadcast
- 显示名 / 界面品牌 -> 屏幕翻译
"""
import base64
import gzip
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(".").resolve()
UPSTREAM = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "upstream").resolve()

OLD_BUNDLE = "com.liu.lingjing.translate"
APP_BUNDLE = "com.wuru.screentranslator"
OLD_PREFIX = "com.liu.lingjing"
NEW_PREFIX = "com.wuru.screentranslator"
GROUP = "group.816bdd632d906e04.5"

REMOVED_IDS = [
    # PBXBuildFile (Share/Widget sources/resources/embed)
    "B40000000000000000000001", "B40000000000000000000002",
    "B50000000000000000000001", "B50000000000000000000002",
    # PBXFileReference (Share/Widget sources and products)
    "A40000000000000000000001", "A40000000000000000000002",
    "A50000000000000000000001", "A50000000000000000000002",
    # PBXGroup (Share/Widget folders)
    "C00000000000000000000005", "C00000000000000000000006",
    # Build phases (Share/Widget)
    "D00000000000000000000008", "D00000000000000000000009",
    "D0000000000000000000000A", "D0000000000000000000000B",
    "D0000000000000000000000C", "D0000000000000000000000D",
    # Container proxies / target dependencies
    "E00000000000000000000003", "E00000000000000000000004",
    "E00000000000000000000005", "E00000000000000000000006",
    # Targets (Share/Widget)
    "F00000000000000000000008", "F00000000000000000000009",
    # Configuration lists (Share/Widget)
    "F00000000000000000000007", "F0000000000000000000000A",
    # Build configurations (Share/Widget)
    "F10000000000000000000007", "F10000000000000000000008",
    "F10000000000000000000009", "F1000000000000000000000A",
]


def remove_object(text: str, oid: str) -> str:
    # 删除对象定义所在行（pbxproj 为一行一个对象）
    text = re.sub(r"(?m)^[ \t]*" + re.escape(oid) + r"\b[^\n]*\n", "", text)
    # 删除内联数组中的引用，如 "ID /* comment */," 或 "ID,"
    text = re.sub(r"[ \t]*" + re.escape(oid) + r"(?: /\*.*?\*/)?,[ \t]*", " ", text)
    text = re.sub(r",[ \t]*" + re.escape(oid) + r"(?: /\*.*?\*/)?", "", text)
    return text


def main() -> int:
    if not (UPSTREAM / "iOS" / "Lingjing.xcodeproj" / "project.pbxproj").exists():
        print("错误: 找不到上游工程:", UPSTREAM, file=sys.stderr)
        return 1

    # 1. 复制上游工程与许可文件
    dst_ios = ROOT / "iOS"
    if dst_ios.exists():
        shutil.rmtree(dst_ios)
    shutil.copytree(UPSTREAM / "iOS", dst_ios)
    for name in ["LICENSE", "THIRD_PARTY_NOTICES.md"]:
        if (UPSTREAM / name).exists():
            shutil.copy2(UPSTREAM / name, ROOT / name)
    (ROOT / "docs").mkdir(exist_ok=True)
    if (UPSTREAM / "README.md").exists():
        shutil.copy2(UPSTREAM / "README.md", ROOT / "docs" / "README_UPSTREAM.md")

    # 2. 删除分享扩展和小组件目录
    for folder in [dst_ios / "LingjingShare", dst_ios / "LingjingWidget"]:
        if folder.exists():
            shutil.rmtree(folder)

    # 3. 从 pbxproj 移除分享扩展 / 小组件相关对象
    pbx_path = dst_ios / "Lingjing.xcodeproj" / "project.pbxproj"
    text = pbx_path.read_text(encoding="utf-8")
    for oid in REMOVED_IDS:
        text = remove_object(text, oid)
    pbx_path.write_text(text, encoding="utf-8")

    # 4. 全局替换包名 / App Group / 通知名 / 品牌显示名
    for path in [pbx_path] + sorted(dst_ios.rglob("*.swift")) + sorted(dst_ios.rglob("*.plist")) + sorted(dst_ios.rglob("*.entitlements")):
        try:
            s = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        s = s.replace(OLD_BUNDLE, APP_BUNDLE)
        s = s.replace(OLD_PREFIX, NEW_PREFIX)
        s = s.replace("group." + APP_BUNDLE, GROUP)
        s = s.replace("CURRENT_PROJECT_VERSION = 1;", "CURRENT_PROJECT_VERSION = 3;")
        s = s.replace("MARKETING_VERSION = 0.1;", "MARKETING_VERSION = 0.1.2;")
        # 品牌文案（先长后短，避免“屏幕翻译翻译”）
        s = s.replace("青译翻译", "屏幕翻译")
        s = s.replace("青译屏幕采集", "屏幕翻译录制")
        s = s.replace("青译智能镜头", "屏幕翻译")
        s = s.replace("青译", "屏幕翻译")
        path.write_text(s, encoding="utf-8")

    # 5. 应用 v0.1.2 的帧新鲜度、看门狗、防递归和 Release 诊断修复。
    # 使用补丁而不是只改已提交 iOS/，确保 Actions 从上游重建时不会覆盖修复。
    encoded = (ROOT / "scripts" / "v0.1.2-fixes.patch.gz.b64").read_text(encoding="ascii")
    patch_bytes = gzip.decompress(base64.b64decode(encoded))
    subprocess.run(["patch", "-p1"], input=patch_bytes, cwd=ROOT, check=True)

    # 6. 校验改造结果
    checks = {}

    def check(name, cond):
        checks[name] = bool(cond)
        if not cond:
            raise SystemExit(f"校验失败: {name}")

    pbx = pbx_path.read_text(encoding="utf-8")
    check("pbxproj 不再含旧包名", OLD_PREFIX not in pbx)
    check("pbxproj 新主包名存在", f"PRODUCT_BUNDLE_IDENTIFIER = {APP_BUNDLE};" in pbx)
    check("pbxproj 新扩展包名存在", f"PRODUCT_BUNDLE_IDENTIFIER = {APP_BUNDLE}.broadcast;" in pbx)
    check("pbxproj 已移除分享扩展", "LingjingShare" not in pbx and "ShareViewController" not in pbx)
    check("pbxproj 已移除小组件", "LingjingWidget" not in pbx)
    check("pbxproj 仅剩 2 个 PBXNativeTarget", pbx.count("isa = PBXNativeTarget;") == 2)
    check("pbxproj targets 仅剩 2 项", "targets = (F00000000000000000000002, F00000000000000000000003, );" in pbx)
    check("嵌入阶段仅剩广播扩展", "files = (B30000000000000000000001, );" in pbx)
    check("主 App 依赖仅剩广播扩展", "dependencies = (E00000000000000000000002, );" in pbx)
    check("pbxproj 仍含广播扩展 target", "LingjingBroadcast" in pbx)
    check("pbxproj 仍引用 2 个配置列表", pbx.count("isa = XCConfigurationList;") == 3)  # 项目 + 主 App + 扩展
    leftover = [oid for oid in REMOVED_IDS if oid in pbx]
    check("pbxproj 不残留已删对象 ID", not leftover)
    for removed in ["LingjingShare", "LingjingWidget"]:
        check(f"已删除目录 {removed}", not (dst_ios / removed).exists())
        check(f"pbxproj 不含 {removed}", removed not in pbx)

    for ent in [dst_ios / "Lingjing/Lingjing.entitlements", dst_ios / "LingjingBroadcast/LingjingBroadcast.entitlements"]:
        s = ent.read_text(encoding="utf-8") if ent.exists() else ""
        check(f"entitlements 存在 {ent.name}", ent.exists())
        check(f"{ent.name} 含新 App Group", GROUP in s)
        check(f"{ent.name} 无旧 App Group", OLD_BUNDLE not in s)

    # 检查源码中不再有旧包名 / 旧 group
    for path in list(dst_ios.rglob("*.swift")) + list(dst_ios.rglob("*.plist")):
        s = path.read_text(encoding="utf-8", errors="ignore")
        if OLD_PREFIX in s or OLD_BUNDLE in s:
            raise SystemExit(f"校验失败: {path} 仍含旧包名/旧 group")
    screen = (dst_ios / "Lingjing/Screen.swift").read_text(encoding="utf-8")
    handler = (dst_ios / "LingjingBroadcast/SampleHandler.swift").read_text(encoding="utf-8")
    check("Screen.swift 新 App Group", f'let sharedGroup = "{GROUP}"' in screen)
    check("SampleHandler.swift 新 App Group", f'private let group = "{GROUP}"' in handler)
    check("v0.1.2 旧译文新鲜度门槛", "FrameSignature.isSame(FrameSignature.make(image), overlaySourceSignature" in screen)
    check("v0.1.2 OCR 看门狗", "resetRecognitionAfterTimeout" in screen)
    check("v0.1.2 防递归兜底", "never feed the recursive mirror" in screen)
    check("v0.1.2 Release 诊断", "DiagnosticLog.write(message)" in screen)
    check("v0.1.2 扩展 JPEG 内存池", "autoreleasepool" in handler and "longestSide: 1440" in handler)
    check("preferredExtension 改为新扩展包名", f'view.preferredExtension = "{APP_BUNDLE}.broadcast"' in screen)
    check("显示名写入主工程", 'INFOPLIST_KEY_CFBundleDisplayName = "屏幕翻译"' in pbx)
    check("广播扩展显示名中文", "屏幕翻译录制" in (dst_ios / "LingjingBroadcast/Info.plist").read_text(encoding="utf-8"))

    notice = (
        "屏幕翻译（Screen Translator）\n"
        "Copyright (c) 2026 wuru960429-art 修改版\n\n"
        "本项目基于 91vrvd/qingyi（青译翻译）修改：\n"
        "  https://github.com/91vrvd/qingyi\n"
        "Copyright (c) 2026 91vrvd，MIT License，完整许可见 LICENSE。\n"
        "修改内容：改包名与 App Group、删除分享扩展与小组件、中文显示名与品牌、\n"
        "新增 GitHub Actions 构建与 IPA 检查脚本、中文安装/验收说明。\n"
    )
    (ROOT / "NOTICE").write_text(notice, encoding="utf-8")

    print("改造完成：")
    print(f"  主 App 包名: {APP_BUNDLE}")
    print(f"  广播扩展包名: {APP_BUNDLE}.broadcast")
    print(f"  App Group: {GROUP}")
    print("  校验项全部通过: " + ", ".join(k for k, v in checks.items() if v))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
