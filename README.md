# Rime German Gloss

用拼音打中文时，候选词旁边会显示对应的德语释义，名词自动带上 der/die/das。平时打字的同时就能顺便记德语单词。

<p align="center">
  <img src="docs/images/preview.png" alt="输入 yin cang 时的候选框，每个候选词后面带德语释义" width="441">
</p>

基于 macOS 上的 [鼠须管 (Squirrel)](https://rime.im) 输入法和 [雾凇拼音](https://github.com/iDvel/rime-ice) 方案，核心是一个 Lua 过滤器。

## 安装

前提：macOS 和 Python 3。

1. **安装鼠须管**：从 [rime.im](https://rime.im) 下载，或 `brew install --cask squirrel`。装好后注销并重新登录，然后在“系统设置 → 键盘 → 输入法”里添加“鼠须管”。
2. **安装雾凇拼音**：按 [rime-ice 的说明](https://github.com/iDvel/rime-ice#安装) 把它的文件放进 `~/Library/Rime`。
3. **下载词典数据**（约 80 MB，不在仓库里）：
   ```bash
   ./tools/fetch_data.sh
   ```
4. **生成对照表并部署**：
   ```bash
   ./tools/update.sh
   ```
   切换一次输入法后生效。

> ⚠️ `update.sh` 会用本仓库 `rime/` 里的文件覆盖 `~/Library/Rime/default.custom.yaml` 和 `rime_ice.custom.yaml`。如果你在这两个文件里有自己的设置，请先把它们合并到 `rime/` 里的对应文件中。

## 使用

- `Control + Shift + G`：打开或关闭德语释义。也可以按 `F4`，在方案菜单里切换“德语 / 无德语”。
- 更新词典：HanDeDict 一直在更新，想用最新数据时重新运行 `tools/fetch_data.sh` 和 `tools/update.sh` 即可。

## 自己补充翻译

词典释义不满意、想隐藏某个词，或者想加词典里没有的词，都可以编辑 `data/overrides.tsv`。一行一个词，例如：

```
学习	lernen; studieren
书	das Buch
打卡	einstempeln
对	-
```

- 左边写简体词，右边写德语，中间用 **Tab** 隔开（不能用空格；写错了运行脚本时会提示是第几行）。
- 释义按原样显示，不会自动加冠词，名词需要自己写上，比如 `das Buch`。
- 释义写成 `-` 表示这个词不显示翻译。文件里已经隐藏了一批常用虚词（的、了、把、被……），因为它们的词典释义大多来自其他读音，容易误导。
- 词典里没有的词会被新加进去。

改完后运行：

```bash
./tools/update.sh
```

运行一次要几秒钟，改多个词时可以全部改完再运行。

不要直接修改 `~/Library/Rime/lua/german_gloss.txt`：它每次运行脚本都会重新生成，手动改动会被覆盖。

## 项目结构

| 路径 | 作用 |
|---|---|
| `tools/fetch_data.sh` | 下载词典数据到 `data/` |
| `tools/build_dict.py` | 把 HanDeDict 精简成“简体词 → 德语释义”对照表，过滤部首、量词等说明，给名词加冠词 |
| `tools/update.sh` | 生成对照表，把 `rime/` 里的文件装进 `~/Library/Rime`，重新部署 |
| `rime/lua/german_gloss.lua` | Lua 过滤器，给候选词加德语注释 |
| `rime/*.custom.yaml` | 把过滤器挂到雾凇拼音上，加开关和快捷键 |
| `data/overrides.tsv` | 手动补充、修改或隐藏的释义 |

## 数据来源与许可

- 中德释义：[HanDeDict](https://github.com/gugray/HanDeDict)，CC BY-SA
- 名词词性：[german-nouns](https://github.com/gambolputty/german-nouns)，整理自德语维基词典，CC BY-SA 4.0
- 拼音方案：[雾凇拼音 rime-ice](https://github.com/iDvel/rime-ice)，GPL-3.0（不包含在本仓库中，需单独安装）

本项目生成的对照表是以上数据的衍生作品，同样按 CC BY-SA 共享。
