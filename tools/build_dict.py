#!/usr/bin/env python3
"""把 HanDeDict (CEDICT 格式) 精简成 Rime Lua 过滤器用的对照表.

输出每行: 简体词<TAB>简短德语释义 (名词带 der/die/das)
用法:
  python3 tools/build_dict.py data/handedict.u8 ~/Library/Rime/lua/german_gloss.txt \
      [--overrides data/overrides.tsv] [--nouns data/german_nouns.csv]

overrides.tsv 里释义写成 "-" 表示这个词不显示翻译.
"""
import argparse
import csv
import html
import re
import sys
import time
from collections import OrderedDict

LINE_RE = re.compile(r"^(\S+) (\S+) \[([^\]]*)\] /(.*)/\s*$")
PAREN_RE = re.compile(r"\s*[(（]([^()（）]*)[)）]")
MAX_TERMS = 3
MAX_LEN = 50
# 不是释义的说明性词条: 部首、读音提示、交叉引用
SKIP_PREFIXES = ("Radikal", "aber Aussprache", "siehe")
# 量词说明, 如 "ZEW für Rollen"
ZEW_RE = re.compile(r"^ZEW\b")

ARTICLE = {"m": "der", "f": "die", "n": "das"}
NOUN_RE = re.compile(r"^[A-ZÄÖÜ][\wäöüß-]*$")


# ---------- 名词性别 ----------

def load_nouns(path: str) -> dict[str, str]:
    """lemma -> 冠词, 如 'der' 或 'der/das'.

    同一 lemma 有多个词条时只取第一个 (维基词典通常把最常用的放前面);
    一个词条内并列多个 genus 时都保留.
    """
    nouns: dict[str, str] = {}
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            lemma = row["lemma"]
            if lemma in nouns or "Substantiv" not in row["pos"]:
                continue
            genera = []
            for key in ("genus", "genus 1", "genus 2", "genus 3", "genus 4"):
                g = row.get(key)
                if g in ARTICLE and ARTICLE[g] not in genera:
                    genera.append(ARTICLE[g])
            if genera:
                nouns[lemma] = "/".join(genera)
    return nouns


def article_for(word: str, nouns: dict[str, str]) -> str | None:
    if word in nouns:
        return nouns[word]
    # 复合词: 性别由最后一个成分决定, 如 Studienkurs -> Kurs (der)
    for i in range(1, len(word) - 3):
        tail = word[i:].capitalize()
        if tail in nouns:
            return nouns[tail]
    return None


def with_article(term: str, nouns: dict[str, str]) -> str:
    if not NOUN_RE.match(term):  # 只处理单个大写词, 词组/短语不动
        return term
    art = article_for(term, nouns)
    return f"{art} {term}" if art else term


# ---------- HanDeDict ----------

def clean_sense(sense: str) -> tuple[list[str], bool]:
    """一个义项 -> (若干德语词条, 是否标为名词 S)."""
    sense = html.unescape(sense.replace("&gt", "&gt;").replace("&lt", "&lt;"))
    sense = sense.split("Bsp.:")[0]
    if "***" in sense:  # 词典里标记为待删除的义项
        return [], False
    is_noun = any(
        tag.split(",")[0].strip() == "S" for tag in PAREN_RE.findall(sense)
    )
    # 反复去括号, 处理嵌套
    prev = None
    while prev != sense:
        prev, sense = sense, PAREN_RE.sub("", sense)
    sense = re.sub(r"<[^>]*>", "", sense)
    terms = []
    for t in re.split(r"[;,]", sense):
        t = t.strip(" .;,")
        # 跳过空的、含汉字的 (多为交叉引用)
        if not t or re.search(r"[\u3400-\u9fff]", t):
            continue
        if t.startswith(SKIP_PREFIXES) or ZEW_RE.match(t):
            continue
        terms.append(t)
    return terms, is_noun


def load_overrides(path: str) -> dict[str, str]:
    result = {}
    errors = []
    with open(path, encoding="utf-8-sig") as f:
        for lineno, line in enumerate(f, 1):
            line = line.rstrip("\r\n")
            if not line.strip() or line.startswith("#"):
                continue
            if "\t" not in line:
                errors.append(f"  第 {lineno} 行没有 Tab: {line}")
                continue
            word, gloss = line.split("\t", 1)
            word, gloss = word.strip(), gloss.strip()
            if not word or not gloss:
                errors.append(f"  第 {lineno} 行缺少词或释义: {line}")
                continue
            result[word] = gloss
    if errors:
        sys.exit(f"{path} 有格式错误 (词和释义之间要用 Tab 隔开):\n" + "\n".join(errors))
    return result


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--overrides")
    ap.add_argument("--nouns")
    args = ap.parse_args()

    overrides = load_overrides(args.overrides) if args.overrides else {}
    nouns = load_nouns(args.nouns) if args.nouns else {}

    senses_by_word: "OrderedDict[str, list[list[str]]]" = OrderedDict()
    with open(args.src, encoding="utf-8-sig") as f:
        for line in f:
            if line.startswith("#"):
                continue
            m = LINE_RE.match(line.rstrip("\n"))
            if not m:
                continue
            senses = []
            for raw in m.group(4).split("/"):
                terms, is_noun = clean_sense(raw)
                if is_noun and nouns:
                    terms = [with_article(t, nouns) for t in terms]
                if terms:
                    senses.append(terms)
            if senses:
                senses_by_word.setdefault(m.group(2), []).extend(senses)

    count = 0
    with open(args.dst, "w", encoding="utf-8") as out:
        for word, senses in senses_by_word.items():
            # 先取每个义项的第一个词, 再按顺序补足
            picked: list[str] = []
            for pool in ([s[0] for s in senses], [t for s in senses for t in s]):
                for t in pool:
                    if len(picked) >= MAX_TERMS:
                        break
                    if t not in picked and len("; ".join(picked + [t])) <= MAX_LEN:
                        picked.append(t)
            if not picked:
                picked = [senses[0][0][:MAX_LEN]]
            gloss = overrides.pop(word, "; ".join(picked))
            if gloss.strip() == "-":  # 用户要求隐藏
                continue
            out.write(f"{word}\t{gloss}\n")
            count += 1
        for word, gloss in overrides.items():  # 词典里没有的覆盖词
            if gloss.strip() == "-":
                continue
            out.write(f"{word}\t{gloss}\n")
            count += 1
    # 版本标记: Lua 据此判断是否需要重新加载
    with open(args.dst + ".version", "w") as v:
        v.write(str(time.time_ns()))
    print(f"wrote {count} entries to {args.dst} ({len(nouns)} nouns with gender)")


if __name__ == "__main__":
    main()
