#!/bin/sh
# 下载 / 更新词典数据到 data/ (两个文件较大, 不放进 git)
set -e
cd "$(dirname "$0")/.."
mkdir -p data
echo "下载 HanDeDict (中德词典, CC BY-SA)..."
curl -fL --progress-bar -o data/handedict.u8 \
  https://raw.githubusercontent.com/gugray/HanDeDict/master/handedict.u8
echo "下载 german-nouns (德语名词词性, CC BY-SA 4.0)..."
curl -fL --progress-bar -o data/german_nouns.csv \
  https://raw.githubusercontent.com/gambolputty/german-nouns/main/german_nouns/nouns.csv
echo "完成。运行 tools/update.sh 生成对照表并部署。"
