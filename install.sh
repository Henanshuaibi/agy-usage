#!/usr/bin/env bash
set -euo pipefail

REPO_RAW="https://raw.githubusercontent.com/Henanshuaibi/agy-usage/main"
BIN_DIR="${HOME}/.local/bin"
CFG_DIR="${HOME}/.config/agy-usage"
TARGET_BIN="${BIN_DIR}/agy-usage"
INSTALL_WIDGET=0

for arg in "$@"; do
  case "$arg" in
    --widget) INSTALL_WIDGET=1 ;;
    -h|--help)
      echo "用法: ./install.sh [--widget]"
      echo "  --widget  同时在 Termux ~/.shortcuts 生成 Antigravity-Usage 桌面小组件脚本"
      exit 0
      ;;
  esac
done

mkdir -p "$BIN_DIR" "$CFG_DIR"

SCRIPT_DIR=""
if [ -n "${BASH_SOURCE[0]:-}" ] && [ -f "${BASH_SOURCE[0]}" ]; then
  SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
fi

if [ -n "$SCRIPT_DIR" ] && [ -f "$SCRIPT_DIR/agy-usage" ]; then
  ln -sf "$SCRIPT_DIR/agy-usage" "$TARGET_BIN"
  chmod +x "$SCRIPT_DIR/agy-usage"
  if [ -f "$SCRIPT_DIR/prices.json" ] && [ ! -f "$CFG_DIR/prices.json" ]; then
    cp "$SCRIPT_DIR/prices.json" "$CFG_DIR/prices.json"
  fi
  echo "已软链安装: $TARGET_BIN -> $SCRIPT_DIR/agy-usage"
else
  if command -v curl >/dev/null 2>&1; then
    curl -fsSL "$REPO_RAW/agy-usage" -o "$TARGET_BIN"
    curl -fsSL "$REPO_RAW/prices.json" -o "$CFG_DIR/prices.json"
  elif command -v wget >/dev/null 2>&1; then
    wget -qO "$TARGET_BIN" "$REPO_RAW/agy-usage"
    wget -qO "$CFG_DIR/prices.json" "$REPO_RAW/prices.json"
  else
    echo "错误: 需要 curl 或 wget 来下载文件" >&2
    exit 1
  fi
  chmod +x "$TARGET_BIN"
  echo "已安装: $TARGET_BIN"
fi

if [ "$INSTALL_WIDGET" -eq 1 ]; then
  SHORTCUT_DIR=""
  if [ -d "/data/data/com.termux/files/home/.shortcuts" ]; then
    SHORTCUT_DIR="/data/data/com.termux/files/home/.shortcuts"
  elif [ -d "${HOME}/.shortcuts" ]; then
    SHORTCUT_DIR="${HOME}/.shortcuts"
  elif [ -n "${PREFIX:-}" ] && [[ "$PREFIX" == *"com.termux"* ]]; then
    SHORTCUT_DIR="${HOME}/.shortcuts"
    mkdir -p "$SHORTCUT_DIR"
  fi

  if [ -n "$SHORTCUT_DIR" ]; then
    WIDGET_FILE="${SHORTCUT_DIR}/Antigravity-Usage"
    if [ -d "/data/data/com.termux/files/usr" ] && [ -f "/etc/os-release" ] && [ -z "${PREFIX:-}" ]; then
      DISTRO="$(. /etc/os-release && echo "${ID:-debian}")"
      cat > "$WIDGET_FILE" <<EOF
#!/data/data/com.termux/files/usr/bin/bash
exec proot-distro login ${DISTRO} -- ${TARGET_BIN} -i
EOF
    else
      cat > "$WIDGET_FILE" <<EOF
#!/data/data/com.termux/files/usr/bin/bash
exec "${TARGET_BIN}" -i
EOF
    fi
    chmod 700 "$WIDGET_FILE"
    echo "已生成 Termux:Widget 快捷脚本: $WIDGET_FILE"
  else
    echo "未检测到 Termux ~/.shortcuts 目录，跳过小组件快捷脚本生成。"
  fi
fi

case ":${PATH}:" in
  *":${BIN_DIR}:"*) ;;
  *)
    echo ""
    echo "提示: ${BIN_DIR} 尚未加入 PATH，可运行下面命令启用："
    echo "  echo 'export PATH=\"\$HOME/.local/bin:\$PATH\"' >> ~/.bashrc && source ~/.bashrc"
    ;;
esac
