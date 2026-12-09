# -*- mode: python ; coding: utf-8 -*-
# PyInstaller 設定：把 黑貓主程式/app.py 打包成「黑貓宅急便工具.app」
# 由 packaging/build_app.sh 呼叫，不要直接雙擊。
import os
import re
from pathlib import Path

ROOT = Path(SPECPATH).parent
SRC = ROOT / "黑貓主程式"
VERSION = re.search(r'^VERSION\s*=\s*"([^"]+)"', (SRC / "app.py").read_text(encoding="utf-8"), re.M).group(1)
TARGET_ARCH = os.environ.get("HEICAT_TARGET_ARCH") or None   # universal2 / arm64 / x86_64

a = Analysis(
    [str(SRC / "app.py")],
    pathex=[str(SRC)],
    datas=[
        (str(SRC / "default_contacts.json"), "."),
        (str(SRC / "EPBReportQuery.java"), "."),
        (str(SRC / "config.yaml.example"), "."),
    ],
    hiddenimports=["certifi"],
    # yaml._yaml 是 PyYAML 的 C 加速模組，沒有通用版（universal2）；排除後自動退回純 Python 版
    excludes=["pytest", "PIL", "numpy", "yaml._yaml", "_yaml"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, [],
    exclude_binaries=True,
    name="HeicatEGS",
    console=False,
    target_arch=TARGET_ARCH,
    codesign_identity=None,      # None = ad-hoc 簽章（沒有 Apple 開發者帳號）
)
coll = COLLECT(exe, a.binaries, a.datas, name="HeicatEGS")
app = BUNDLE(
    coll,
    name="黑貓宅急便工具.app",
    icon=str(Path(SPECPATH) / "AppIcon.icns"),
    bundle_identifier="com.heicat-egs-tool.app",
    version=VERSION,
    info_plist={
        "CFBundleName": "黑貓宅急便工具",
        "CFBundleDisplayName": "黑貓宅急便工具",
        "CFBundleShortVersionString": VERSION,
        "CFBundleVersion": VERSION,
        "CFBundleDevelopmentRegion": "zh_TW",
        "NSHighResolutionCapable": True,
        # Apple 晶片的 Mac 一律以原生 arm64 執行，不走 Rosetta（Intel 模式）。
        # 否則 macOS 26 起會跳「即將結束支援基於 Intel 架構的 App」通知。
        "LSArchitecturePriority": ["arm64", "x86_64"],
        "LSRequiresNativeExecution": True,
        "LSApplicationCategoryType": "public.app-category.business",
        "NSHumanReadableCopyright": "STUDIO A 內部使用",
    },
)
