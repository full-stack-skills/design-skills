#!/bin/bash
set -eu
root="$(cd "$(dirname "$0")" && pwd -P)"
plugins="${HX_PLUGINS:-/Applications/HBuilderX.app/Contents/HBuilderX/plugins}"
mode="$1"
export UNI_INPUT_DIR="$(cd "$root/$mode" && pwd -P)" NODE_ENV=production UNI_PLATFORM=h5
export UNI_OUTPUT_DIR="$root/previews/$mode" UNI_MINIMIZE=true
if [ -e "$UNI_OUTPUT_DIR" ]; then echo '请使用空白构建副本'; exit 1; fi
if [ "$mode" = uni ]; then
  cd "$plugins/uniapp-cli"
  NODE_OPTIONS=--openssl-legacy-provider "$plugins/node18/node" bin/uniapp-cli.js
elif [ "$mode" = x ] || [ "$mode" = lime ]; then
  cd "$plugins/uniapp-cli-vite"
  export UNI_HBUILDERX_PLUGINS="$plugins" UNI_CLI_CONTEXT="$PWD" VITE_ROOT_DIR="$UNI_INPUT_DIR"
  "$plugins/node18/node" node_modules/@dcloudio/vite-plugin-uni/bin/uni.js build -p h5
else
  exit 2
fi
test -f "$UNI_OUTPUT_DIR/index.html"
