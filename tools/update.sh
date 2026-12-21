#!/bin/sh
# 重新生成德语对照表并让鼠须管重新部署
set -e
cd "$(dirname "$0")/.."
python3 tools/build_dict.py data/handedict.u8 "$HOME/Library/Rime/lua/german_gloss.txt" --overrides data/overrides.tsv --nouns data/german_nouns.csv
"/Library/Input Methods/Squirrel.app/Contents/MacOS/Squirrel" --reload
echo "已重新部署。切换一下输入法（或新开一个输入框）后生效。"
