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

## 短视频稿技能（bazi-video-script）

`.claude/skills/bazi-video-script/`：为 2–3 分钟八字知识短视频写稿，观众边看边对照自己的盘。共用上面的原文库。

| 路径 | 说明 |
|---|---|
| `SKILL.md` | 三个系列（日主速查 / 月令细讲 / 日柱）、固定开头与结尾、对照式口播、措辞红线、稿件格式 |
| `scripts/lookup.py` | 取一期要用的原文和行号：`--gan 丙 --overview`、`--gan 丙 --zhi 辰`、`--rizhu 丙辰` |
| `scripts/retime.py` | 按字数重算时间码、估算时长 |
| `scripts/verify.py` | 核对上屏原文是否逐字一致、行号、时长、固定开头与结尾、凶断词 |
| `references/pose_library.md` | 通用姿势库：13 个姿势、统一规格、Codex 提示词 |
| `references/characters.md` | 角色设定集（定格动画质感、皮影造型、Q 版）：10 天干角色、12 地支房子、固定风格词、跳帧做法、给 Codex 的生图任务 |
| `scripts/split_sheet.py` | 把 2×2 姿势拼图切成单张透明 PNG，统一大小、脚底对齐 |
| `samples/` | 样稿：丙火十二月速查、丙火·月柱辰、丙火·月柱申酉（合并期） |

## 更新原文库后

```bash
python3 .claude/skills/bazi-ziwei-report/scripts/build_index.py
python3 -c "import shutil; shutil.make_archive('bazi-ziwei-report','zip','.claude/skills','bazi-ziwei-report')"
```

## 来源与版权

古籍正文出自中文维基文库、国学梦、chinesebooks.github.io 录入本，各文件开头和各篇下方都注明了来源链接。韦千里《千里命稿》只摘录论证必需的短句。
