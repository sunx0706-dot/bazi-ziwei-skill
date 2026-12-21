# 五书网页对读清单

库内正文按来源页分段，去掉标点、数字、拉丁字母、空白和标题等，保留汉字原字形。自段首每 16 字切一块，尾块保留。在对应网页去标签后的全文中查找连续字串。表中分子为找到的块数，分母为总块数。

全量单向检索。第二遍对未命中块使用 OpenCC t2s 及少量异体字归并。两列均非正确率。异体字、图表、站点缺文、换序和排版均可能造成差异。命中也不能排除两边共有的错字、网页另有段落或底本误署。篇目标题、目录和源链接不作正文。第三轮另见[正文顺序比对及差异定位](unmatched.md)。

| 本地底本 | 对应页数 | 比对汉字 | 原字匹配 | 归并后匹配 | 归并后占比 |
|---|---:|---:|---:|---:|---:|
| 子平真诠 | 50 | 26169 | 1655/1655 | 1655/1655 | 100.00% |
| 滴天髓阐微 | 64 | 109870 | 6897/6897 | 6897/6897 | 100.00% |
| 三命通会 | 88 | 255902 | 15722/16040 | 15745/16040 | 98.16% |
| 穷通宝鉴 | 1 | 26156 | 1521/1635 | 1595/1635 | 97.55% |
| 渊海子平 | 1 | 45886 | 2077/2868 | 2760/2868 | 96.23% |
| 合计 | 204 | 463983 | 27872/29095 | 28652/29095 | 98.48% |

## 逐页结果

| 书 | 在线对应页 | 仓库行号 | 原字匹配 | 归并后匹配 |
|---|---|---:|---:|---:|
| 子平真诠 | [序](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215755.html) | 62–74 | 32/32 | 32/32 |
| 子平真诠 | [凡例](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215754.html) | 77–95 | 44/44 | 44/44 |
| 子平真诠 | [一．论十干十二支](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215753.html) | 98–106 | 36/36 | 36/36 |
| 子平真诠 | [二、论阴阳生克](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215752.html) | 109–217 | 221/221 | 221/221 |
| 子平真诠 | [三、论阴阳生死](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215751.html) | 220–228 | 36/36 | 36/36 |
| 子平真诠 | [四、论十干配合性情](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215750.html) | 231–239 | 28/28 | 28/28 |
| 子平真诠 | [五、论十干合而不合](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215749.html) | 242–256 | 35/35 | 35/35 |
| 子平真诠 | [六、论十干得时不旺失时不弱](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215748.html) | 259–267 | 30/30 | 30/30 |
| 子平真诠 | [七、论刑冲会合解法](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215747.html) | 270–284 | 35/35 | 35/35 |
| 子平真诠 | [八、论用神](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215746.html) | 287–295 | 28/28 | 28/28 |
| 子平真诠 | [九、论用神成败救应](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215745.html) | 298–308 | 41/41 | 41/41 |
| 子平真诠 | [十、论用神变化](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215744.html) | 311–323 | 36/36 | 36/36 |
| 子平真诠 | [十一、论用神纯杂](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215743.html) | 326–334 | 12/12 | 12/12 |
| 子平真诠 | [十二、 论用神格局高低](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215742.html) | 337–351 | 35/35 | 35/35 |
| 子平真诠 | [十三、论用神因成得败因败得成](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215741.html) | 354–362 | 17/17 | 17/17 |
| 子平真诠 | [十四、论用神配气候得失](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215740.html) | 365–383 | 28/28 | 28/28 |
| 子平真诠 | [十五、论相神紧要](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215739.html) | 386–396 | 25/25 | 25/25 |
| 子平真诠 | [十六、论杂气如何取用](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215738.html) | 399–413 | 43/43 | 43/43 |
| 子平真诠 | [十七、论墓库刑冲之说](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215737.html) | 416–428 | 31/31 | 31/31 |
| 子平真诠 | [十八、论四吉神能破格](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215736.html) | 431–437 | 12/12 | 12/12 |
| 子平真诠 | [十九、论四凶神能成格](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215735.html) | 440–444 | 7/7 | 7/7 |
| 子平真诠 | [二十、论生克先后分吉凶](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215734.html) | 447–465 | 30/30 | 30/30 |
| 子平真诠 | [二十一、论星辰无关格局](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215733.html) | 468–476 | 30/30 | 30/30 |
| 子平真诠 | [二十二、论外格用舍](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215732.html) | 479–487 | 14/14 | 14/14 |
| 子平真诠 | [二十三、论宫分用神配六亲](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215731.html) | 490–498 | 14/14 | 14/14 |
| 子平真诠 | [二十四、论妻子](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215730.html) | 501–513 | 46/46 | 46/46 |
| 子平真诠 | [二十五、论行运](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215729.html) | 516–542 | 39/39 | 39/39 |
| 子平真诠 | [二十六、论行运成格变格](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215728.html) | 545–557 | 18/18 | 18/18 |
| 子平真诠 | [二十七、论喜忌干支有别](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215727.html) | 560–566 | 14/14 | 14/14 |
| 子平真诠 | [二十八、论支中喜忌逢运透清](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215726.html) | 569–575 | 21/21 | 21/21 |
| 子平真诠 | [二十九、论时说拘泥格局](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215725.html) | 578–596 | 17/17 | 17/17 |
| 子平真诠 | [三十、论时说以讹传讹](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215724.html) | 599–609 | 27/27 | 27/27 |
| 子平真诠 | [三十一、论正官](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215723.html) | 612–624 | 33/33 | 33/33 |
| 子平真诠 | [三十二、论正官取运](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215722.html) | 627–641 | 19/19 | 19/19 |
| 子平真诠 | [三十三、论财](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215721.html) | 644–666 | 46/46 | 46/46 |
| 子平真诠 | [三十四、论财取运](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215720.html) | 669–683 | 13/13 | 13/13 |
| 子平真诠 | [三十五、论印绶](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215719.html) | 686–708 | 38/38 | 38/38 |
| 子平真诠 | [三十六、论印绶取运](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215718.html) | 711–727 | 13/13 | 13/13 |
| 子平真诠 | [三十七、论食神](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215717.html) | 730–752 | 27/27 | 27/27 |
| 子平真诠 | [三十八、论食神取运](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215716.html) | 755–765 | 10/10 | 10/10 |
| 子平真诠 | [三十九、论偏官](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215715.html) | 768–790 | 39/39 | 39/39 |
| 子平真诠 | [四十、论偏官取运](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215714.html) | 793–805 | 14/14 | 14/14 |
| 子平真诠 | [四十一、论伤官](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215713.html) | 808–830 | 47/47 | 47/47 |
| 子平真诠 | [四十二、论伤官取运](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215712.html) | 833–845 | 12/12 | 12/12 |
| 子平真诠 | [四十三、论阳刃](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215711.html) | 848–860 | 33/33 | 33/33 |
| 子平真诠 | [四十四、论阳刃取运](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215710.html) | 863–869 | 6/6 | 6/6 |
| 子平真诠 | [四十五、论建禄月劫](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215709.html) | 872–900 | 41/41 | 41/41 |
| 子平真诠 | [四十六、论建禄月劫取运](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215708.html) | 903–915 | 17/17 | 17/17 |
| 子平真诠 | [四十七、论杂格](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215707.html) | 918–946 | 78/78 | 78/78 |
| 子平真诠 | [四十八(附) 论杂格取运](https://chinesebooks.github.io/yijingshuji/zipingzhenquan/215706.html) | 949–1056 | 87/87 | 87/87 |
| 滴天髓阐微 | [序·序](https://www.guoxuemeng.com/guoxue/548874.html) | 77–95 | 21/21 | 21/21 |
| 滴天髓阐微 | [上篇·天道](https://www.guoxuemeng.com/guoxue/548877.html) | 98–108 | 9/9 | 9/9 |
| 滴天髓阐微 | [上篇·坤道](https://www.guoxuemeng.com/guoxue/548880.html) | 111–121 | 8/8 | 8/8 |
| 滴天髓阐微 | [上篇·人道](https://www.guoxuemeng.com/guoxue/548883.html) | 124–138 | 34/34 | 34/34 |
| 滴天髓阐微 | [上篇·知命](https://www.guoxuemeng.com/guoxue/548886.html) | 141–185 | 86/86 | 86/86 |
| 滴天髓阐微 | [上篇·理气](https://www.guoxuemeng.com/guoxue/548889.html) | 188–210 | 36/36 | 36/36 |
| 滴天髓阐微 | [上篇·配合](https://www.guoxuemeng.com/guoxue/548892.html) | 213–237 | 40/40 | 40/40 |
| 滴天髓阐微 | [上篇·天干](https://www.guoxuemeng.com/guoxue/548895.html) | 240–340 | 252/252 | 252/252 |
| 滴天髓阐微 | [上篇·地支](https://www.guoxuemeng.com/guoxue/548898.html) | 343–465 | 230/230 | 230/230 |
| 滴天髓阐微 | [上篇·干支总论](https://www.guoxuemeng.com/guoxue/548901.html) | 468–758 | 444/444 | 444/444 |
| 滴天髓阐微 | [上篇·形象](https://www.guoxuemeng.com/guoxue/548904.html) | 761–939 | 231/231 | 231/231 |
| 滴天髓阐微 | [上篇·方局](https://www.guoxuemeng.com/guoxue/548907.html) | 942–1050 | 161/161 | 161/161 |
| 滴天髓阐微 | [上篇·八格](https://www.guoxuemeng.com/guoxue/548910.html) | 1053–1129 | 162/162 | 162/162 |
| 滴天髓阐微 | [上篇·体用](https://www.guoxuemeng.com/guoxue/548913.html) | 1132–1168 | 100/100 | 100/100 |
| 滴天髓阐微 | [上篇·精神](https://www.guoxuemeng.com/guoxue/548915.html) | 1171–1203 | 69/69 | 69/69 |
| 滴天髓阐微 | [上篇·月令](https://www.guoxuemeng.com/guoxue/548917.html) | 1206–1228 | 43/43 | 43/43 |
| 滴天髓阐微 | [上篇·生时](https://www.guoxuemeng.com/guoxue/548919.html) | 1231–1241 | 37/37 | 37/37 |
| 滴天髓阐微 | [上篇·衰旺](https://www.guoxuemeng.com/guoxue/548921.html) | 1244–1376 | 182/182 | 182/182 |
| 滴天髓阐微 | [上篇·中和](https://www.guoxuemeng.com/guoxue/548923.html) | 1379–1401 | 50/50 | 50/50 |
| 滴天髓阐微 | [上篇·源流](https://www.guoxuemeng.com/guoxue/548926.html) | 1404–1440 | 92/92 | 92/92 |
| 滴天髓阐微 | [上篇·通关](https://www.guoxuemeng.com/guoxue/548929.html) | 1443–1477 | 63/63 | 63/63 |
| 滴天髓阐微 | [上篇·官杀](https://www.guoxuemeng.com/guoxue/548932.html) | 1480–1682 | 258/258 | 258/258 |
| 滴天髓阐微 | [上篇·伤官](https://www.guoxuemeng.com/guoxue/548935.html) | 1685–1877 | 206/206 | 206/206 |
| 滴天髓阐微 | [上篇·清气](https://www.guoxuemeng.com/guoxue/548938.html) | 1880–1908 | 63/63 | 63/63 |
| 滴天髓阐微 | [上篇·浊气](https://www.guoxuemeng.com/guoxue/548941.html) | 1911–1939 | 47/47 | 47/47 |
| 滴天髓阐微 | [上篇·真神](https://www.guoxuemeng.com/guoxue/548944.html) | 1942–1970 | 41/41 | 41/41 |
| 滴天髓阐微 | [上篇·假神](https://www.guoxuemeng.com/guoxue/548947.html) | 1973–2001 | 66/66 | 66/66 |
| 滴天髓阐微 | [上篇·刚柔](https://www.guoxuemeng.com/guoxue/548950.html) | 2004–2038 | 74/74 | 74/74 |
| 滴天髓阐微 | [上篇·顺逆](https://www.guoxuemeng.com/guoxue/548953.html) | 2041–2069 | 45/45 | 45/45 |
| 滴天髓阐微 | [上篇·寒暖](https://www.guoxuemeng.com/guoxue/548956.html) | 2072–2106 | 55/55 | 55/55 |
| 滴天髓阐微 | [上篇·燥湿](https://www.guoxuemeng.com/guoxue/548959.html) | 2109–2143 | 47/47 | 47/47 |
| 滴天髓阐微 | [上篇·隐显](https://www.guoxuemeng.com/guoxue/548962.html) | 2146–2168 | 39/39 | 39/39 |
| 滴天髓阐微 | [上篇·众寡](https://www.guoxuemeng.com/guoxue/548965.html) | 2171–2199 | 40/40 | 40/40 |
| 滴天髓阐微 | [上篇·震兑](https://www.guoxuemeng.com/guoxue/548968.html) | 2202–2244 | 64/64 | 64/64 |
| 滴天髓阐微 | [上篇·坎离](https://www.guoxuemeng.com/guoxue/548971.html) | 2247–2287 | 59/59 | 59/59 |
| 滴天髓阐微 | [下篇·夫妻](https://www.guoxuemeng.com/guoxue/548974.html) | 2290–2354 | 65/65 | 65/65 |
| 滴天髓阐微 | [下篇·子女](https://www.guoxuemeng.com/guoxue/548977.html) | 2357–2445 | 95/95 | 95/95 |
| 滴天髓阐微 | [下篇·父母](https://www.guoxuemeng.com/guoxue/548980.html) | 2448–2482 | 61/61 | 61/61 |
| 滴天髓阐微 | [下篇·兄弟](https://www.guoxuemeng.com/guoxue/548983.html) | 2485–2505 | 40/40 | 40/40 |
| 滴天髓阐微 | [下篇·何知](https://www.guoxuemeng.com/guoxue/548986.html) | 2508–2758 | 405/405 | 405/405 |
| 滴天髓阐微 | [下篇·女命](https://www.guoxuemeng.com/guoxue/548988.html) | 2761–2951 | 290/290 | 290/290 |
| 滴天髓阐微 | [下篇·小儿](https://www.guoxuemeng.com/guoxue/548991.html) | 2954–3006 | 90/90 | 90/90 |
| 滴天髓阐微 | [下篇·才德](https://www.guoxuemeng.com/guoxue/548994.html) | 3009–3037 | 53/53 | 53/53 |
| 滴天髓阐微 | [下篇·奋郁](https://www.guoxuemeng.com/guoxue/548997.html) | 3040–3074 | 63/63 | 63/63 |
| 滴天髓阐微 | [下篇·恩怨](https://www.guoxuemeng.com/guoxue/549000.html) | 3077–3105 | 51/51 | 51/51 |
| 滴天髓阐微 | [下篇·闲神](https://www.guoxuemeng.com/guoxue/549003.html) | 3108–3172 | 107/107 | 107/107 |
| 滴天髓阐微 | [下篇·从象](https://www.guoxuemeng.com/guoxue/549006.html) | 3175–3255 | 101/101 | 101/101 |
| 滴天髓阐微 | [下篇·化象](https://www.guoxuemeng.com/guoxue/549008.html) | 3258–3298 | 82/82 | 82/82 |
| 滴天髓阐微 | [下篇·假从](https://www.guoxuemeng.com/guoxue/549011.html) | 3301–3341 | 56/56 | 56/56 |
| 滴天髓阐微 | [下篇·假化](https://www.guoxuemeng.com/guoxue/549014.html) | 3344–3384 | 71/71 | 71/71 |
| 滴天髓阐微 | [下篇·顺局](https://www.guoxuemeng.com/guoxue/549017.html) | 3387–3453 | 78/78 | 78/78 |
| 滴天髓阐微 | [下篇·反局](https://www.guoxuemeng.com/guoxue/549020.html) | 3456–3592 | 182/182 | 182/182 |
| 滴天髓阐微 | [下篇·战局](https://www.guoxuemeng.com/guoxue/549023.html) | 3595–3641 | 65/65 | 65/65 |
| 滴天髓阐微 | [下篇·合局](https://www.guoxuemeng.com/guoxue/549026.html) | 3644–3696 | 75/75 | 75/75 |
| 滴天髓阐微 | [下篇·君象](https://www.guoxuemeng.com/guoxue/549028.html) | 3699–3721 | 30/30 | 30/30 |
| 滴天髓阐微 | [下篇·臣象](https://www.guoxuemeng.com/guoxue/549030.html) | 3724–3758 | 44/44 | 44/44 |
| 滴天髓阐微 | [下篇·母象](https://www.guoxuemeng.com/guoxue/549033.html) | 3761–3783 | 29/29 | 29/29 |
| 滴天髓阐微 | [下篇·子象](https://www.guoxuemeng.com/guoxue/549036.html) | 3786–3808 | 32/32 | 32/32 |
| 滴天髓阐微 | [下篇·性情](https://www.guoxuemeng.com/guoxue/549039.html) | 3811–4121 | 362/362 | 362/362 |
| 滴天髓阐微 | [下篇·疾病](https://www.guoxuemeng.com/guoxue/549042.html) | 4124–4342 | 335/335 | 335/335 |
| 滴天髓阐微 | [下篇·出身](https://www.guoxuemeng.com/guoxue/549045.html) | 4345–4549 | 243/243 | 243/243 |
| 滴天髓阐微 | [下篇·地位](https://www.guoxuemeng.com/guoxue/549047.html) | 4552–4692 | 143/143 | 143/143 |
| 滴天髓阐微 | [下篇·岁运](https://www.guoxuemeng.com/guoxue/549049.html) | 4695–4783 | 149/149 | 149/149 |
| 滴天髓阐微 | [下篇·贞元](https://www.guoxuemeng.com/guoxue/549051.html) | 4786–4795 | 46/46 | 46/46 |
| 三命通会 | [卷一](https://zh.wikisource.org/zh-hans/三命通會/卷一) | 9–1263 | 1257/1300 | 1265/1300 |
| 三命通会 | [卷二](https://zh.wikisource.org/zh-hans/三命通會/卷二) | 1266–2350 | 1113/1136 | 1114/1136 |
| 三命通会 | [卷三](https://zh.wikisource.org/zh-hans/三命通會/卷三) | 2353–3422 | 1066/1089 | 1067/1089 |
| 三命通会 | [卷四](https://zh.wikisource.org/zh-hans/三命通會/卷四) | 3425–4087 | 696/717 | 696/717 |
| 三命通会 | [卷五](https://zh.wikisource.org/zh-hans/三命通會/卷五) | 4090–4527 | 494/512 | 494/512 |
| 三命通会 | [卷六](https://zh.wikisource.org/zh-hans/三命通會/卷六) | 4530–6064 | 1684/1758 | 1691/1758 |
| 三命通会 | [卷七](https://zh.wikisource.org/zh-hans/三命通會/卷七) | 6067–6662 | 685/704 | 686/704 |
| 三命通会 | [卷八](https://zh.wikisource.org/zh-hans/三命通會/卷八) | 6665–8268 | 1334/1383 | 1335/1383 |
| 三命通会 | [卷九](https://zh.wikisource.org/zh-hans/三命通會/卷九) | 8271–9855 | 1327/1375 | 1331/1375 |
| 三命通会 | [看命口诀一](https://www.guoxuemeng.com/guoxue/549281.html) | 9858–9886 | 19/19 | 19/19 |
| 三命通会 | [看命口诀二](https://www.guoxuemeng.com/guoxue/549282.html) | 9889–9951 | 44/44 | 44/44 |
| 三命通会 | [看命口诀三](https://www.guoxuemeng.com/guoxue/549283.html) | 9954–9996 | 29/29 | 29/29 |
| 三命通会 | [看命口诀四](https://www.guoxuemeng.com/guoxue/549284.html) | 9999–10031 | 22/22 | 22/22 |
| 三命通会 | [看命口诀五](https://www.guoxuemeng.com/guoxue/549285.html) | 10034–10088 | 38/38 | 38/38 |
| 三命通会 | [看命口诀六](https://www.guoxuemeng.com/guoxue/549286.html) | 10091–10131 | 30/30 | 30/30 |
| 三命通会 | [看命口诀七](https://www.guoxuemeng.com/guoxue/549287.html) | 10134–10214 | 41/41 | 41/41 |
| 三命通会 | [看命口诀八](https://www.guoxuemeng.com/guoxue/549288.html) | 10217–10253 | 32/32 | 32/32 |
| 三命通会 | [看命口诀九](https://www.guoxuemeng.com/guoxue/549289.html) | 10256–10300 | 32/32 | 32/32 |
| 三命通会 | [看命口诀十](https://www.guoxuemeng.com/guoxue/549290.html) | 10303–10371 | 45/45 | 45/45 |
| 三命通会 | [看命口诀十一](https://www.guoxuemeng.com/guoxue/549291.html) | 10374–10480 | 71/71 | 71/71 |
| 三命通会 | [看命口诀十二](https://www.guoxuemeng.com/guoxue/549292.html) | 10483–10559 | 47/47 | 47/47 |
| 三命通会 | [看命口诀十三](https://www.guoxuemeng.com/guoxue/549293.html) | 10562–10622 | 84/84 | 84/84 |
| 三命通会 | [看命口诀十四](https://www.guoxuemeng.com/guoxue/549294.html) | 10625–10699 | 78/78 | 78/78 |
| 三命通会 | [巫咸撮要一](https://www.guoxuemeng.com/guoxue/549295.html) | 10702–10768 | 31/31 | 31/31 |
| 三命通会 | [巫咸撮要二](https://www.guoxuemeng.com/guoxue/549296.html) | 10771–10835 | 36/36 | 36/36 |
| 三命通会 | [巫咸撮要三](https://www.guoxuemeng.com/guoxue/549297.html) | 10838–11014 | 76/76 | 76/76 |
| 三命通会 | [巫咸撮要四](https://www.guoxuemeng.com/guoxue/549298.html) | 11017–11123 | 39/39 | 39/39 |
| 三命通会 | [巫咸撮要五](https://www.guoxuemeng.com/guoxue/549299.html) | 11126–11182 | 28/28 | 28/28 |
| 三命通会 | [巫咸撮要六](https://www.guoxuemeng.com/guoxue/549300.html) | 11185–11397 | 86/86 | 86/86 |
| 三命通会 | [玉井奥诀一](https://www.guoxuemeng.com/guoxue/549301.html) | 11400–11472 | 59/59 | 59/59 |
| 三命通会 | [玉井奥诀二](https://www.guoxuemeng.com/guoxue/549302.html) | 11475–11499 | 18/18 | 18/18 |
| 三命通会 | [玉井奥诀三](https://www.guoxuemeng.com/guoxue/549303.html) | 11502–11632 | 87/87 | 87/87 |
| 三命通会 | [玉井奥诀四](https://www.guoxuemeng.com/guoxue/549304.html) | 11635–11765 | 87/87 | 87/87 |
| 三命通会 | [玉井奥诀五](https://www.guoxuemeng.com/guoxue/549305.html) | 11768–11790 | 22/22 | 22/22 |
| 三命通会 | [玉井奥诀六](https://www.guoxuemeng.com/guoxue/549306.html) | 11793–11845 | 52/52 | 52/52 |
| 三命通会 | [玉井奥诀七](https://www.guoxuemeng.com/guoxue/549307.html) | 11848–11996 | 161/161 | 161/161 |
| 三命通会 | [玉井奥诀八](https://www.guoxuemeng.com/guoxue/549308.html) | 11999–12015 | 26/26 | 26/26 |
| 三命通会 | [玉井奥诀九](https://www.guoxuemeng.com/guoxue/549309.html) | 12018–12068 | 62/62 | 62/62 |
| 三命通会 | [玉井奥诀十](https://www.guoxuemeng.com/guoxue/549310.html) | 12071–12097 | 35/35 | 35/35 |
| 三命通会 | [玉井奥诀十一](https://www.guoxuemeng.com/guoxue/549311.html) | 12100–12174 | 82/82 | 82/82 |
| 三命通会 | [玉井奥诀十二](https://www.guoxuemeng.com/guoxue/549312.html) | 12177–12269 | 96/96 | 96/96 |
| 三命通会 | [玉井奥诀十三](https://www.guoxuemeng.com/guoxue/549313.html) | 12272–12306 | 31/31 | 31/31 |
| 三命通会 | [玉井奥诀十四](https://www.guoxuemeng.com/guoxue/549314.html) | 12309–12361 | 56/56 | 56/56 |
| 三命通会 | [玉井奥诀十五](https://www.guoxuemeng.com/guoxue/549315.html) | 12364–12400 | 39/39 | 39/39 |
| 三命通会 | [玉井奥诀十六](https://www.guoxuemeng.com/guoxue/549316.html) | 12403–12455 | 65/65 | 65/65 |
| 三命通会 | [玉井奥诀十七](https://www.guoxuemeng.com/guoxue/549317.html) | 12458–12510 | 65/65 | 65/65 |
| 三命通会 | [玉井奥诀十八](https://www.guoxuemeng.com/guoxue/549318.html) | 12513–12549 | 48/48 | 48/48 |
| 三命通会 | [玉井奥诀十九](https://www.guoxuemeng.com/guoxue/549319.html) | 12552–12590 | 46/46 | 46/46 |
| 三命通会 | [玉井奥诀二十](https://www.guoxuemeng.com/guoxue/549320.html) | 12593–12627 | 42/42 | 42/42 |
| 三命通会 | [玉井奥诀二十一](https://www.guoxuemeng.com/guoxue/549321.html) | 12630–12704 | 79/79 | 79/79 |
| 三命通会 | [玉井奥诀二十二](https://www.guoxuemeng.com/guoxue/549322.html) | 12707–12753 | 72/72 | 72/72 |
| 三命通会 | [气象篇一](https://www.guoxuemeng.com/guoxue/549323.html) | 12756–12788 | 42/42 | 42/42 |
| 三命通会 | [气象篇二](https://www.guoxuemeng.com/guoxue/549324.html) | 12791–12845 | 65/65 | 65/65 |
| 三命通会 | [气象篇三](https://www.guoxuemeng.com/guoxue/549325.html) | 12848–12910 | 71/71 | 71/71 |
| 三命通会 | [气象篇四](https://www.guoxuemeng.com/guoxue/549326.html) | 12913–12965 | 72/72 | 72/72 |
| 三命通会 | [六神篇](https://www.guoxuemeng.com/guoxue/549327.html) | 12968–13094 | 183/183 | 183/183 |
| 三命通会 | [憎爱赋](https://www.guoxuemeng.com/guoxue/549328.html) | 13097–13175 | 90/90 | 90/90 |
| 三命通会 | [消息赋一](https://www.guoxuemeng.com/guoxue/549329.html) | 13178–13260 | 162/162 | 162/162 |
| 三命通会 | [消息赋二](https://www.guoxuemeng.com/guoxue/549330.html) | 13263–13327 | 161/161 | 161/161 |
| 三命通会 | [消息赋三](https://www.guoxuemeng.com/guoxue/549331.html) | 13330–13382 | 125/125 | 125/125 |
| 三命通会 | [消息赋四](https://www.guoxuemeng.com/guoxue/549332.html) | 13385–13415 | 58/58 | 58/58 |
| 三命通会 | [消息赋五](https://www.guoxuemeng.com/guoxue/549333.html) | 13418–13488 | 158/158 | 158/158 |
| 三命通会 | [消息赋六](https://www.guoxuemeng.com/guoxue/549334.html) | 13491–13575 | 159/159 | 159/159 |
| 三命通会 | [消息赋八](https://www.guoxuemeng.com/guoxue/549335.html) | 13578–13630 | 101/101 | 101/101 |
| 三命通会 | [通玄子撰集](https://www.guoxuemeng.com/guoxue/549336.html) | 13633–13651 | 8/8 | 8/8 |
| 三命通会 | [明通赋一](https://www.guoxuemeng.com/guoxue/549337.html) | 13654–13746 | 59/59 | 59/59 |
| 三命通会 | [明通赋二](https://www.guoxuemeng.com/guoxue/549338.html) | 13749–14019 | 154/154 | 154/154 |
| 三命通会 | [明通赋三](https://www.guoxuemeng.com/guoxue/549339.html) | 14022–14288 | 154/154 | 154/154 |
| 三命通会 | [明通赋四](https://www.guoxuemeng.com/guoxue/549340.html) | 14291–14533 | 154/154 | 154/154 |
| 三命通会 | [明通赋五](https://www.guoxuemeng.com/guoxue/549341.html) | 14536–14676 | 82/82 | 82/82 |
| 三命通会 | [喜忌篇](https://www.guoxuemeng.com/guoxue/549342.html) | 14679–14801 | 42/42 | 42/42 |
| 三命通会 | [继善篇](https://www.guoxuemeng.com/guoxue/549343.html) | 14804–14998 | 60/60 | 60/60 |
| 三命通会 | [元理赋](https://www.guoxuemeng.com/guoxue/549344.html) | 15001–15513 | 272/272 | 272/272 |
| 三命通会 | [真宝赋](https://www.guoxuemeng.com/guoxue/549345.html) | 15516–16134 | 349/349 | 349/349 |
| 三命通会 | [金声玉振赋](https://www.guoxuemeng.com/guoxue/549346.html) | 16137–16437 | 180/180 | 180/180 |
| 三命通会 | [金鼎神秘赋](https://www.guoxuemeng.com/guoxue/549347.html) | 16440–16444 | 182/182 | 182/182 |
| 三命通会 | [络绎赋](https://www.guoxuemeng.com/guoxue/549348.html) | 16447–16451 | 42/42 | 42/42 |
| 三命通会 | [金玉赋](https://www.guoxuemeng.com/guoxue/549349.html) | 16454–16458 | 85/85 | 85/85 |
| 三命通会 | [心镜五七赋](https://www.guoxuemeng.com/guoxue/549350.html) | 16461–16465 | 40/40 | 40/40 |
| 三命通会 | [造微论](https://www.guoxuemeng.com/guoxue/549351.html) | 16468–16472 | 49/49 | 49/49 |
| 三命通会 | [人鉴论](https://www.guoxuemeng.com/guoxue/549352.html) | 16475–16479 | 49/49 | 49/49 |
| 三命通会 | [元妙论](https://www.guoxuemeng.com/guoxue/549353.html) | 16482–16486 | 81/81 | 81/81 |
| 三命通会 | [精微论](https://www.guoxuemeng.com/guoxue/549354.html) | 16489–16493 | 49/49 | 49/49 |
| 三命通会 | [惊神论](https://www.guoxuemeng.com/guoxue/549355.html) | 16496–16500 | 47/47 | 47/47 |
| 三命通会 | [明津先生骨髓歌](https://www.guoxuemeng.com/guoxue/549356.html) | 16503–16507 | 50/50 | 50/50 |
| 三命通会 | [搜髓歌](https://www.guoxuemeng.com/guoxue/549357.html) | 16510–16514 | 55/55 | 55/55 |
| 三命通会 | [四言独步](https://www.guoxuemeng.com/guoxue/549358.html) | 16517–16521 | 109/109 | 109/109 |
| 三命通会 | [五言独步](https://www.guoxuemeng.com/guoxue/549359.html) | 16524–16527 | 29/29 | 29/29 |
| 穷通宝鉴 | [全书](https://zh.wikisource.org/zh-hans/窮通寶鑑) | 6–2210 | 1521/1635 | 1595/1635 |
| 渊海子平 | [全书](https://zh.wikisource.org/zh-hans/淵海子平) | 6–4968 | 2077/2868 | 2760/2868 |

## 另读材料

以下用于查异文、版本及作者观点，不计入上表。

- [四库本提要](https://zh.wikisource.org/wiki/三命通會_(四庫全書本))
- [四库本三命通会卷1](https://zh.wikisource.org/wiki/三命通會_(四庫全書本)/卷01)
- [四库本三命通会卷2](https://zh.wikisource.org/wiki/三命通會_(四庫全書本)/卷02)
- [四库本三命通会卷3](https://zh.wikisource.org/wiki/三命通會_(四庫全書本)/卷03)
- [四库本三命通会卷4](https://zh.wikisource.org/wiki/三命通會_(四庫全書本)/卷04)
- [四库本三命通会卷5](https://zh.wikisource.org/wiki/三命通會_(四庫全書本)/卷05)
- [四库本三命通会卷6](https://zh.wikisource.org/wiki/三命通會_(四庫全書本)/卷06)
- [四库本三命通会卷7](https://zh.wikisource.org/wiki/三命通會_(四庫全書本)/卷07)
- [四库本三命通会卷8](https://zh.wikisource.org/wiki/三命通會_(四庫全書本)/卷08)
- [四库本三命通会卷9](https://zh.wikisource.org/wiki/三命通會_(四庫全書本)/卷09)
- [四库本三命通会卷10](https://zh.wikisource.org/wiki/三命通會_(四庫全書本)/卷10)
- [四库本三命通会卷11](https://zh.wikisource.org/wiki/三命通會_(四庫全書本)/卷11)
- [四库本三命通会卷12](https://zh.wikisource.org/wiki/三命通會_(四庫全書本)/卷12)
- [滴天髓](https://zh.wikisource.org/wiki/滴天髓)
- [千里命稿·格局篇](https://chinesebooks.github.io/yijingshuji/qianliminggao/115101.html)
- [千里命稿·强弱篇](https://chinesebooks.github.io/yijingshuji/qianliminggao/115105.html)
