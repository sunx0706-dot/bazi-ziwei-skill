# 命盘大乱斗 · 视频页面工具

## 文件
- `ceo_video.html`：页面模板（不含数据，不要直接打开）
- `export_episode.py`：把排盘结果写进模板，生成每期页面
- `episodes/<人物>.json`：每期配置（出生资料 + 手写文案）
- `ceo_video_<人物>.html`：生成好的本期页面，直接用浏览器打开录制

## 做新的一期
1. 复制 `episodes/jensen.json`，改 `input`（出生日期、时间、性别、经度）和文案
   （hook、cover、timeline、highlights、hot、verdict 等）；把上一期人物名加进 `done`。
2. 运行：
   python3 export_episode.py episodes/新人物.json
   默认调用仓库里的 .claude/skills/bazi-ziwei-report/scripts/paipan.py（需先 pip install lunar_python iztro-py），可用 --paipan 指定。
3. 打开生成的 `ceo_video_新人物.html`。

## 录制方式
前三段（钩子、选人、履历）自动播放；到命盘页后停住，由你用鼠标讲解：
- 点宫位、天干地支、大运格子：高亮（可以连续点多个，再点一次取消）
- 点空白处：取消全部高亮
- 点底部年份按钮：切换流年（再点一次关闭）
- 讲完按空格进入下期预告

## 录制按键（键盘备用）
| 键 | 作用 |
|---|---|
| 空格 / → | 下一段（钩子 → 选人 → 履历 → 命盘 → 下期预告） |
| ← | 上一段 |
| 1–9 / 0 | 讲解高亮 / 取消 |
| ] / [ | 下一年 / 上一年流年（首次按 ] 从当前年开始）；\ 关闭 |
| P | 导出两张封面（1280×720、1080×1440） |
| V | 横竖屏切换（或网址加 ?v=1） |
| H | 隐藏提示；L 显示高亮名称；M 手动点选 |
| R | 从头播放 |

网址参数：`?v=1` 竖屏；`&s=3` 直接进命盘；`&auto=0` 履历后不自动跳命盘。
