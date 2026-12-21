# Rime German Gloss

用中文拼音打字时，在候选词旁边显示德语释义，名词带 der/die/das。为学德语而做。

```
xuexi →  1. 学习 〔lernen; studieren〕
zhuozi → 1. 桌子 〔der Tisch〕
```

基于 macOS 上的 [鼠须管 (Squirrel)](https://rime.im) 输入法和 [雾凇拼音](https://github.com/iDvel/rime-ice) 方案，用一个 Lua 过滤器实现。

## 安装

需要：macOS、Python 3。

1. **安装鼠须管**：从 [rime.im](https://rime.im) 下载，或 `brew install --cask squirrel`。装好后注销重新登录，在“系统设置 → 键盘 → 输入法”里添加“鼠须管”。
2. **安装雾凇拼音**：按 [rime-ice 的说明](https://github.com/iDvel/rime-ice#安装) 把它的文件放进 `~/Library/Rime`。
3. **下载词典数据**（约 80 MB，不在仓库里）：
   ```bash
   ./tools/fetch_data.sh
   ```
4. **生成对照表并部署**：
   ```bash
   ./tools/update.sh
   ```
   切换一下输入法后生效。

> ⚠️ `update.sh` 会用本仓库 `rime/` 里的文件覆盖 `~/Library/Rime/default.custom.yaml` 和 `rime_ice.custom.yaml`。如果你在这两个文件里有自己的设置，先合并进 `rime/` 里的版本。

## 使用

- `Control + Shift + G`：开关德语释义。也可以按 `F4` 在方案菜单里切换“德语 / 无德语”。
- 更新词典数据：再跑一次 `tools/fetch_data.sh` 和 `tools/update.sh`。HanDeDict 每天都会更新。

## 自己补充翻译

编辑 `data/overrides.tsv`，一行一个词，例如：

```
学习	lernen; studieren
书	das Buch
打卡	einstempeln
对	-
```

- 左边写简体词，右边写德语，中间用 **Tab 键**隔开，不能用空格。
- 写什么就显示什么，名词想带冠词就自己写上，比如 `das Buch`。
- 释义写成 `-`：这个词不显示翻译。
- 词典里没有的词会新加进去。

改完后运行：

```bash
./tools/update.sh
```

每次运行要几秒钟，改多个词可以一起改完再运行一次。

不要直接改 `~/Library/Rime/lua/german_gloss.txt`。那个文件每次运行脚本都会被重新生成，手动改的内容会丢失。

## 项目结构

| 路径 | 作用 |
|---|---|
| `tools/fetch_data.sh` | 下载词典数据到 `data/` |
| `tools/build_dict.py` | 把 HanDeDict 精简成“简体词 → 德语释义”对照表，名词加冠词 |
| `tools/update.sh` | 生成对照表，把 `rime/` 里的文件装进 `~/Library/Rime`，重新部署 |
| `rime/lua/german_gloss.lua` | Lua 过滤器，给候选词加德语注释 |
| `rime/*.custom.yaml` | 把过滤器挂到雾凇拼音上，加开关和快捷键 |
| `data/overrides.tsv` | 手动覆盖的释义 |

## 数据来源与许可

- 中德释义：[HanDeDict](https://github.com/gugray/HanDeDict)，CC BY-SA
- 名词词性：[german-nouns](https://github.com/gambolputty/german-nouns)，整理自德语维基词典，CC BY-SA 4.0
- 拼音方案：[雾凇拼音 rime-ice](https://github.com/iDvel/rime-ice)，GPL-3.0（不包含在本仓库中，需单独安装）

由本项目生成的对照表属于以上数据的衍生作品，按 CC BY-SA 共享。
