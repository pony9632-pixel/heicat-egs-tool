#!/bin/bash
# 把黑貓工具打包成 Mac App。
# 用法：packaging/build_app.sh
# 產出（都在專案根的 dist/）：
#   黑貓宅急便工具.app            可直接雙擊
#   HeicatEGS-<版號>.zip         給 App 自動更新用（release.sh 會上傳）
#   HeicatEGS-<版號>.dmg         給同事第一次安裝用
set -euo pipefail

PKG_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(dirname "$PKG_DIR")"
SRC="$ROOT/黑貓主程式"
VENV="$PKG_DIR/.build-venv"
DIST="$ROOT/dist"

# 需要 python.org 的通用版（universal2）Python，才能打包出 Intel 與 Apple 晶片都能跑的 App
PY="$(ls -d /Library/Frameworks/Python.framework/Versions/3.*/bin/python3 2>/dev/null | sort -rV | head -1 || true)"
[[ -n "$PY" ]] || { echo "❌ 找不到 python.org 版 Python 3"; exit 1; }

if [[ ! -x "$VENV/bin/python" ]]; then
    echo "▶ 建立打包用虛擬環境…"
    "$PY" -m venv "$VENV"
fi
"$VENV/bin/python" -m pip install --quiet --upgrade pip
"$VENV/bin/python" -m pip install --quiet -r "$SRC/requirements.txt" -r "$PKG_DIR/requirements-build.txt"

[[ -f "$PKG_DIR/AppIcon.icns" ]] || "$VENV/bin/python" "$PKG_DIR/make_icon.py"

VERSION="$(sed -n 's/^VERSION *= *"\(.*\)"/\1/p' "$SRC/app.py")"
echo "▶ 打包 v$VERSION（架構：${HEICAT_TARGET_ARCH:-本機}）…"

# 在系統暫存區打包與簽章，不在專案資料夾內做：
# 專案若放在有 iCloud 同步的桌面，系統會替檔案加上 FinderInfo 等屬性，簽章驗證會因此失敗。
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
W_APP="$WORK/out/黑貓宅急便工具.app"
"$VENV/bin/python" -m PyInstaller --noconfirm --log-level WARN \
    --distpath "$WORK/out" --workpath "$WORK/build" "$PKG_DIR/heicat.spec"

# 清掉多餘屬性（例如 Python 安裝檔帶來的 quarantine），再對整個 bundle 做 ad-hoc 簽章
# （沒有 Apple 開發者帳號，所以不是正式簽章，第一次開啟仍需手動放行）
xattr -cr "$W_APP"
codesign --force --deep --sign - "$W_APP"
codesign --verify --deep --strict "$W_APP"

W_ZIP="$WORK/HeicatEGS-$VERSION.zip"
W_DMG="$WORK/HeicatEGS-$VERSION.dmg"
ditto -c -k --keepParent "$W_APP" "$W_ZIP"

mkdir "$WORK/stage"
ditto "$W_APP" "$WORK/stage/黑貓宅急便工具.app"
ln -s /Applications "$WORK/stage/Applications"
hdiutil create -quiet -volname "黑貓宅急便工具" -srcfolder "$WORK/stage" -ov -format UDZO "$W_DMG"

# 驗證：zip 解開後、DMG 掛載後的 .app 簽章都必須完整
mkdir "$WORK/unzip" && ditto -x -k "$W_ZIP" "$WORK/unzip"
codesign --verify --deep --strict "$WORK/unzip/黑貓宅急便工具.app"
MNT="$WORK/mnt" && mkdir "$MNT"
hdiutil attach -quiet -nobrowse -readonly -mountpoint "$MNT" "$W_DMG"
codesign --verify --deep --strict "$MNT/黑貓宅急便工具.app" || { hdiutil detach -quiet "$MNT"; exit 1; }
hdiutil detach -quiet "$MNT"
echo "✓ zip 與 DMG 內的 App 簽章驗證通過"

rm -rf "$DIST" && mkdir -p "$DIST"
cp "$W_ZIP" "$W_DMG" "$DIST/"
ditto "$W_APP" "$DIST/黑貓宅急便工具.app"   # 方便本機直接雙擊測試；要給同事請用 DMG

echo "✅ 完成（架構：$(lipo -archs "$W_APP/Contents/MacOS/HeicatEGS")）："
du -sh "$DIST"/*
