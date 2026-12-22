# bazi-ziwei-skill

八字 × 紫微斗数完整命盘报告的 Claude skill（V3.2）。

## 八字原局与大运评分 V3.1

macOS 双击根目录的 [打开八字评分.command](打开八字评分.command)。保留终端窗口，按 Control+C 停止。页面仅监听本机回环地址，不记录输入。打开后先展示示例。可输入公历时间或点击「直接选四柱」。按年、月、日、时逐柱选择。每柱先选天干，再选相配的地支，改动前一项会清空后续选择。年干决定十二个月柱，日干决定时柱，晚子时另列保留当日日柱的选项。指定立春年份（1901–2099）后，还会按北京时间标准时的交节时刻筛选可选日柱和时柱。年份留空时不反查日期，日柱列全六十甲子。指定一步大运也按先干后支点选。生成报告后可复制或打印成 PDF。首次启动需安装 Python 3 或 uv，可能联网安装依赖。

**直接选四柱**时，点「男」或「女」，选完时支就会自动排八步大运。默认「双向」并列男女各八步。切换性别会立即更新大运，原局不变。每个盘直接显示取格、加扣与取舍依据。每步大运分别给出相对原局的结论。条件冲突时说明哪些作用不计分。每个方向单列实扣、被抵消与低于原局的步数。原局出现化气候选时，点开分数下方的取舍说明，可查看相合位置、月时、根气和各书分歧。展开任一步可查运干、运支、结构作用、减免及原文。展开「取格比较」可查看多条路径、专格反证和未选原因。普通格分别计配合基础、实际接应、主路与辅助、力量集中和成格层次。化气、专旺、从儿、从财、从杀满足条件时独立计分。成格层次与分数分开显示，大运另列补格、破格、救格或变格等判断。也可以选「只算原局」或「指定一步」。需要估算起止日期时，请用公历出生日期和具体时刻。

- [评分标准 PDF](output/pdf/八字评分标准V3.1.pdf) · [评分标准、算法、边界和示范话术](.claude/skills/bazi-ziwei-report/references/scoring.md)
- [原文校核及例外](.claude/skills/bazi-ziwei-report/references/review.md) · [离线五书阅读页](五书原文与评分校核.html)
- [完整评分示例](examples/原局评分示例.md) · [四柱双向排运示例](examples/四柱自动排运示例.md) · [大运合成示例](examples/原局与大运评分示例.pdf)

原局从 0 分开始，按 35、25、20、10、10 五项累加，再扣除瑕疵经救应减免后的实扣分，最低显示 0 分。原局分只按四柱计算。可用 `--luck 乙酉` 单独试算指定大运。用四柱或公历生时自动排八步大运时，传 `--gender 女`、`--gender 男` 或 `--gender 双向`。每步整盘分 = 固定原局分 + 运干变化 + 运支变化，限 0–100 分。单步净变动最多 ±12，跨步不累计，不计流年。

命令行用法如下。评分仅依赖 lunar_python，完整命盘另需 iztro-py。

```bash
python3 -m venv .venv
.venv/bin/python -m pip install lunar_python==1.5.0 iztro-py
SCRIPTS=.claude/skills/bazi-ziwei-report/scripts
.venv/bin/python "$SCRIPTS/score.py" --pillars 乙亥 壬午 庚辰 壬午
.venv/bin/python "$SCRIPTS/score.py" --date 1995-06-18 --time 12:30 --lon 121.47 --json
.venv/bin/python "$SCRIPTS/score.py" --pillars 乙亥 壬午 庚辰 壬午 --gender 双向
.venv/bin/python "$SCRIPTS/score.py" --pillars 乙亥 壬午 庚辰 壬午 --luck 乙酉
.venv/bin/python "$SCRIPTS/score.py" --date 1995-06-18 --time 12:30 --lon 121.47 --gender 女
.venv/bin/python "$SCRIPTS/score_web.py"
.venv/bin/python -m unittest discover -s tests -v
```

用 `.venv/bin/python tools/audit_scoring.py` 复算去重后的古籍命例及每盘六十运柱。可加 `--save old.json` 保存本版快照，换版后加 `--compare old.json` 核对高低分、取格名称和大运加减的变化。仅使用仓库命例。评分标准改动后，安装 Python Markdown 并运行 `tools/build_rules.py` 重新生成网页版。

完整排盘用 `paipan.py --candidates` 可并列临界盘。评分器默认并列，指定 `--confirmed` 可跳过前后 15 分钟候选盘。子时换日的差异仍保留。所有分数按项目规则推导，仅供传统文化交流。

## 使用

- **Claude Code**：会话里选上本仓库后，`.claude/skills/bazi-ziwei-report/` 会作为项目 skill 自动加载。之后只要提供出生日期、时间、性别、出生地即可。
- **claude.ai**：把 `bazi-ziwei-report.zip` 上传到 设置 → Capabilities → Skills。

## 内容

| 路径 | 说明 |
|---|---|
| `.claude/skills/bazi-ziwei-report/SKILL.md` | 流程与出处纪律 |
| `scripts/paipan.py` | 排盘：真太阳时、四柱、人元司令、根气、结构扫描、大运流年、紫微十二宫与飞化、流月 |
| `scripts/find_cases.py` | 古籍命例对照 |
| `scripts/build_index.py` | 由全文重建主题索引与命例库 |
| `references/` | 已核验原文库（子平真诠、滴天髓阐微、穷通宝鉴、三命通会、渊海子平、紫微斗数全书）、四家依据、主题索引、命例库、V3.2 模板 |

依赖：`pip install lunar_python iztro-py`

## 更新原文库后

```bash
python3 .claude/skills/bazi-ziwei-report/scripts/build_index.py
(cd .claude/skills && zip -r -FS ../../bazi-ziwei-report.zip bazi-ziwei-report -x '*/__pycache__/*' '*.pyc' '*.DS_Store')
```

运行 `find_cases.py --rejected` 可查看配对待核的古籍记录。相似度检索默认去重并排除配对失败的记录。

## 重建原文对读材料

下列命令供重新校核时使用。正常评分可离线运行。首次抓取 220 个公开页面，需要网络。对读工具会复用路径中的本地缓存。底本变动后要重新检查调候行号，运行测试。

```bash
.venv/bin/python -m pip install opencc-python-reimplemented==0.1.7 Markdown==3.11.4 beautifulsoup4==4.15.0 astronomy-engine==2.1.19
.venv/bin/python tools/check_calendar.py
.venv/bin/python tools/audit_sources.py .git/source-audit --fetch
.venv/bin/python tools/build_reader.py
```

## 来源与版权

古籍正文出自中文维基文库、国学梦、chinesebooks.github.io 录入本，各文件开头和各篇下方都注明了来源链接。韦千里《千里命稿》只摘录论证必需的短句。
