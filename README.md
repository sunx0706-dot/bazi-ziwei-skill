# bazi-ziwei-skill

八字 × 紫微斗数完整命盘报告的 Claude skill（V3.2）。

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

## 三个技能怎么分

| 技能 | 用途 | 怎么叫它 |
|---|---|---|
| `bazi-ziwei-report` | **私下讲解**：给当事人的完整八字 + 紫微报告 | "排盘 / 批八字 / 看紫微" + 出生资料 |
| `bazi-nature-video` | **出视频**：把一个人的盘讲成"他的天地"，9 步白话自然解盘 | "做视频 / 视频解盘" + 四柱或出生资料 |
| `bazi-video-script` | **出视频**：按"日主 × 月份"一期讲一类人，上课式纯讲解 | "出一期 / 下一期 / 讲丙火生在 X 月" |

两个视频技能都只**读取** `bazi-ziwei-report` 的脚本和原文库，不修改它。真人的出生资料和解盘稿不存进仓库。

## 讲解稿技能（bazi-video-script）

| 路径 | 说明 |
|---|---|
| `SKILL.md` | 上课式讲解的结构、写法、依据表格式、写稿流程 |
| `scripts/lookup.py` | 取一期要用的原文和行号：`--gan 丙 --overview`、`--gan 丙 --zhi 辰`、`--rizhu 丙辰` |
| `scripts/check_basis.py` | 逐字核对稿件末尾"依据"表里的古籍原文和行号，并查凶断词（讲解稿、视频解盘稿都能用） |
| `scripts/verify.py`、`scripts/retime.py` | 旧的 2–3 分钟对照式短视频稿用：核对上屏原文、估算时长 |
| `samples/讲解_*.md` | 讲解样稿：丙火申月、酉月、戌月、亥月、子月，申酉月合讲、亥子月合讲 |
| `samples/L*.md` | 旧格式样稿 |

## 视频解盘技能（bazi-nature-video）

`SKILL.md`：固定 9 步（他的天地 → 季节和时辰 → 脚下的地形 → 长出来的风景 → 风景之间的变化 → 冷热和强弱 → 他最需要什么 → 古书里的同类 → 接下来的季节），再加"落到现实"和一句话总结；排盘和古例调用 `bazi-ziwei-report` 的脚本。

## 其他

- `.claude/skills/video-analyze/`：拆解参考视频（切镜头、口播转文字、截图拼图、节奏统计）。
- `.claude/skills/cangjie-skill/`：把书、长视频、课程蒸馏成技能（MIT，上游 kangarooking/cangjie-skill）。
- `tools/八字讲课黑板.html`：讲课用的网页黑板，单文件，双击打开。

## 更新原文库后

```bash
python3 .claude/skills/bazi-ziwei-report/scripts/build_index.py
python3 -c "import shutil; shutil.make_archive('bazi-ziwei-report','zip','.claude/skills','bazi-ziwei-report')"
```

## 来源与版权

古籍正文出自中文维基文库、国学梦、chinesebooks.github.io 录入本，各文件开头和各篇下方都注明了来源链接。韦千里《千里命稿》只摘录论证必需的短句。
