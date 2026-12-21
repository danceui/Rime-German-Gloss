## 自己补充翻译:
编辑 data/overrides.tsv, 一行一个词, 例如:
学习	lernen; studieren
书	Buch; schreiben
打卡	einstempeln
左边写简体词，右边写德语，中间用 Tab 键隔开，不能用空格。
写成 der Tisch 这样带冠词也可以，写什么就显示什么。
在终端运行：
~/Smart-Keyboard/tools/update.sh
update.sh 每次运行大约几秒钟，改多个词可以一起改完再运行一次。
不要直接改 ~/Library/Rime/lua/german_gloss.txt。那个文件每次运行脚本都会被重新生成，手动改的内容会丢失。