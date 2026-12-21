#!/bin/sh
# 生成德语对照表, 安装 Lua 脚本和配置到鼠须管, 然后重新部署
set -e
cd "$(dirname "$0")/.."
RIME="$HOME/Library/Rime"

if [ ! -f data/handedict.u8 ] || [ ! -f data/german_nouns.csv ]; then
  echo "缺少词典数据, 先运行 tools/fetch_data.sh" >&2
  exit 1
fi

mkdir -p "$RIME/lua"
python3 tools/build_dict.py data/handedict.u8 "$RIME/lua/german_gloss.txt" \
  --overrides data/overrides.tsv --nouns data/german_nouns.csv
cp rime/lua/german_gloss.lua "$RIME/lua/"
cp rime/default.custom.yaml rime/rime_ice.custom.yaml "$RIME/"

"/Library/Input Methods/Squirrel.app/Contents/MacOS/Squirrel" --reload
echo "已重新部署。切换一下输入法（或新开一个输入框）后生效。"
