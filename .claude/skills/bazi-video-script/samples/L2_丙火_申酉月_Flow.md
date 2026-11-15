# Flow 镜头表 · L2 丙火日主 · 月柱申、酉

对应稿件：`L2_丙火_申酉月.md`。用 Google Flow（Veo 3.1）生成每个镜头的视频，再在剪映里拼接、配口播、叠字。

## 准备素材（Codex 出，一次性）

- 角色参考图：`03_bing.png`、`05_wu.png`、`07_geng.png`、`09_ren.png`（已有）；辛金、癸水先用合影 `12_group_stopmotion.png`，镜头里不稳再补单人图。
- 场景图：沿用 `L2_丙火_申酉月_拼装.md` 第二节的 14 张空场景（提示词不变）。Flow 里当作场景参考。
- 姿势库和道具**不用再做**了，动作交给 Flow。

## 在 Flow 里怎么做

1. 新建项目，画幅选**横版 16:9**，模型选 Veo 3.1（想省额度先用 Fast 版试）。
2. 大部分镜头用 **Ingredients to Video（参考图生成视频）**：上传表里列的角色图和场景图，粘贴英文提示词。
3. 标了"首尾帧"的镜头用 **Frames to Video**：先让 Codex 出首帧和尾帧（角色站在场景里），上传后粘贴提示词。
4. 每个镜头先生成 2 条，挑一条最好的下载，命名 `s01.mp4` …
5. 声音：提示词里只要了音效，不要台词和音乐。剪映里把音效音量调到 30% 左右垫在口播下面，不合适就静音。

## 剪映后期

- 定格感主要靠提示词里的"12 frames per second, slightly choppy"。如果生成出来还是太流畅，把片段发给我，我用脚本把每段统一抽成每秒 12 帧（画面一顿一顿，时长不变）再发回；剪映本身导出没有 12 帧选项。
- 片段按口播长度裁剪；口播比片段长时，在片段最后一帧"定格"补足。
- 古籍原文、字幕、结论卡按表里"叠字"一栏加。

## 每条提示词共用的开头和结尾

每个镜头的提示词 = **开头** + 该镜头的描述 + **结尾**。下表只写了中间部分，复制时把三段拼起来。

开头：

```
Handcrafted stop-motion animated film shot in a real miniature set. Chibi characters exactly matching the reference images (same faces, hair, costumes, colors), with shadow-puppet inspired design: layered colored leather and thick paper with cut-out lace patterns, segmented limbs with small brass rivets. Fully three-dimensional figures standing in the set, no strings, no rods, no display bases. Cinematic warm practical light and cool shadows, soft haze, shallow depth of field, visible handmade textures.
```

结尾：

```
Stop-motion animation at 12 frames per second, slightly choppy handmade movement with small pauses, expressive cartoon timing. Locked-off camera with a very slow push-in. Horizontal 16:9 widescreen. No text, no subtitles, no letters, no dialogue, no music; only light playful sound effects.
```

## 镜头表

| 镜头 | 口播 | 方式 · 参考图 | 镜头描述（中间部分） | 叠字 |
|---|---|---|---|---|
| s01 | 0:00–0:09 开头、节气 | 参考图：丙火 + autumn_stage | `Bing, the sun-halo boy, sits on a small autumn theater stage with his back to the camera. He hears someone call him, jumps in surprise, spins around, bounces up and down and waves both arms at the camera with a huge grin, then points straight at the viewer. Sound: a little "ding", springy bounce.` | 丙火日主｜月柱申、酉｜申 立秋—白露、酉 白露—寒露 |
| s02 | 0:09–0:14 秋天的夕阳 | 参考图：丙火 + hilltop_dusk | `Bing sits on a felt hilltop at dusk hugging his knees. The sky slowly darkens to deep amber, his sun halo dims, he blinks slowly twice and yawns sleepily. Sound: soft wind, a tiny yawn.` | — |
| s03 | 0:14–0:18 怕土 | 首尾帧（首帧：丙火坐山头、戊土只露头顶；尾帧：戊土张开斗篷盖住丙火、画面很暗、只看到丙火的眼睛）+ 参考图：丙火、戊土 | `Wu, the mountain-bodied giant uncle, slowly rises from behind the hill, spreads his huge earth-colored cape over Bing. Everything goes dark except Bing's two eyes blinking under the cape. Sound: a soft muffled "poof".` | 「日近西山，见土皆晦」 |
| s04 | 0:18–0:23 要水 | 参考图：丙火、壬水 + lake_night_dark | `Night lakeside, the lake is dark. Bing stands on the shore looking sad. Ren, the blue-robed wave swordsman, surfs onto the lake on a big curling paper wave. The moment he arrives, the lake lights up with a golden reflection of Bing's halo and the little lanterns on the shore turn on one by one. Bing jumps for joy. Sound: splash, a bright chime.` | 「惟日照湖海，暮夜光天」 |
| s05 | 0:23–0:25 最需要壬 | 参考图：丙火、壬水 + lake_night_bright | `Bing runs across the shore and jumps into a big hug with Ren, knocking Ren backward a little; Ren laughs. Sound: quick footsteps, a soft bump.` | 大字：壬 |
| s06 | 0:25–0:29 申酉相反 | 参考图：丙火 + autumn_street | `Bing stands between a small stone fortress (left) and a golden jewel pavilion (right). He turns his head left, then right, then left again quickly, then shrugs at the camera with a puzzled face. Sound: quick whoosh, whoosh.` | 申 ≠ 酉 |
| s07 | 0:29–0:36 申里藏壬 | 参考图：庚金、戊土、壬水 + shen_fortress | `Close shot of the stone fortress with three wooden windows. The left shutter creaks open and Geng, the silver-armored axe general, peeks out; the right shutter opens and Wu peeks out; then the middle shutter bursts open and Ren leans out waving, with paper-cut water gushing out of the window into the moat. Sound: three creaks, a big splash.` | 申月 = 怕壬太多 |
| s08 | 0:36–0:44 戊拦水 | 参考图：丙火、戊土、壬水 + autumn_stage | `A huge curling paper wave with Ren riding on top rushes toward Bing from the left. Wu jumps in between and plants his big feet; the wave splashes on his face, he blinks once, and the wave calms down. Then Bing, Wu and Ren stand side by side at the front of the stage, proud. Sound: wave rush, a solid "thud", a tiny victory trumpet.` | 「如壬多，取戊制方妙」「有壬透干，又见戊土出干，可云科甲」 |
| s09 | 0:44–0:52 一仁可化 | 参考图：戊土、丙火 + autumn_stage | `A crowd of tiny blue wave-soldiers made of curling paper waves charges from the left. Wu calmly raises one palm. They all brake suddenly, the last ones bump into the ones in front and pile up, then they all bow politely. Bing peeks out from behind Wu wearing a tiny official hat. Sound: marching drums, a screech, soft "boing" bumps.` | 「众杀猖狂，一仁可化」 |
| s10 | 0:52–0:55 多壬没戊 | 参考图：丙火 + flood_stage | `Glossy blue water rises around Bing in three jerky steps; each time he flinches and finally stands on a tiny rock in the middle, worried but cute, nobody around. Sound: three gurgles.` | 多壬 没戊 = 压力大 |
| s11 | 0:55–1:00 戊藏在下面 | 参考图：丙火、戊土 + shen_fortress | `Bing climbs a short wooden ladder leaning on the fortress wall; the ladder ends halfway up. Wu reaches out from a low window but can't reach him. Bing sits on the top rung and shrugs. Sound: tap-tap climbing, a questioning "hmm?".` | 「如戊藏支内，不过生员」 |
| s12 | 1:00–1:04 事情多反而来劲 | 参考图：丙火 + workshop | `In a cozy workshop, Bing juggles paper scrolls; more and more scrolls join until he juggles a big arc of them, grinning wider and wider, halo blazing. Sound: whoosh whoosh, cheerful.` | 角标：推演 |
| s13 | 1:04–1:15 酉里只有辛 | 参考图：丙火、合影（辛金）+ you_pavilion | `Bing stands in front of the golden jewel pavilion on dry cracked ground, holding an empty wooden bucket. The round window opens and Xin, the jeweled young lady with a small mirror, leans out; gold coins sparkle on the sill. Bing's eyes turn into sparkling stars and he forgets the bucket. Sound: window creak, coin jingle, sparkle.` | 酉月 = 怕没壬｜角标：推演 |
| s14 | 1:15–1:23 一壬高透 | 参考图：丙火、壬水 + two_level_stage | `On the lower level Bing stands among many little paper flames. Ren appears on the upper balcony with a big blue jar and pours a clear waterfall into the small pool beside Bing; the pool glows gold and Bing beams. Sound: pouring water, a chime.` | 「四柱多丙，一壬高透为奇」「一壬藏支，亦主秀才」 |
| s15 | 1:23–1:28 没壬用癸 | 参考图：丙火、合影（癸水）+ autumn_garden | `Gui, the tiny girl with an oil-paper umbrella, twirls her umbrella and sprinkles a light drizzle over Bing, who glows brightly; the drizzle thins and stops, Gui shrugs apologetically and Bing's glow fades back. Sound: light rain, then a small "drip".` | 「若无壬水，癸亦可用，但功名不久」 |
| s16 | 1:28–1:33 土多困水 | 参考图：壬水 + autumn_stage | `Ren walks happily holding a rolled scroll; earth-brick walls pop up around him one by one until he sits inside a square brick pit, scroll open, a tiny idea spark above his head, looking up helplessly. Sound: thunk thunk thunk.` | 「或戊多困水则假作斯文」 |
| s17 | 1:33–1:50 从财反转 | 参考图：丙火、合影（辛金）+ you_pavilion_gold | `Gold coins and jewels pour out of the pavilion doors. Xin steps out and offers her hand to Bing. Bing drops his bucket, which clatters and spins away, takes her hand, and they walk together along the glowing coin path toward the camera. Sound: dramatic two-note sting, coin jingles, bucket clang.` | 反转｜「如辛出干，不见比劫，此从才格，反主富贵」「亲戚提拔，妻贤内助」｜从格需专业判断 |
| s18 | 1:50–1:57 看大运 | 参考图：丙火、壬水 + dayun_road | `Bing walks along a miniature road lined with eight small lantern gates, getting smaller in the distance; the fourth gate lights up as he reaches it, and Ren stands under it waving. Sound: footsteps, a chime.` | 大运 · 窗口期 |
| s19 | 1:57–2:02 整张表 | 参考图：丙火 + autumn_stage | `Bing unrolls a large completely blank cream paper scroll and holds it up flat toward the camera, smiling. The scroll stays blank. Sound: paper unrolling.` | 结论卡叠在卷轴上 |
| s20 | 2:02– 结尾 | 参考图：丙火、戊土、壬水 + autumn_stage（Flow 参考图数量有限，庚金、辛金可省） | `Bing points at the camera; then Wu and Ren pop up behind him one after another from behind a low stage wall, and everyone waves together while small paper maple leaves fall. Sound: pop, pop, cheerful ending.` | 截图存好｜你月柱是什么字？｜下期讲你 |

## 注意

- Flow 生成的每段约 8 秒。口播超过 8 秒的镜头（s01、s07、s08、s09、s13、s14、s17），挑最好的部分用，剩下的时间用最后一帧定格补，或者用 Flow 的"延长"功能接着生成。
- 角色走样时：重新生成，或换成首尾帧方式（让 Codex 先出首帧，角色更可控）。
- 图里出现文字或像文字的花纹，重新生成。
