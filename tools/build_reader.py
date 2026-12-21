"""把五书及校核资料打包为单文件离线阅读页。依赖 Python Markdown。"""
import json
import re
from pathlib import Path
from markdown import markdown

ROOT=Path(__file__).resolve().parents[1]
REF=ROOT/".claude/skills/bazi-ziwei-report/references"
NAMES={"review":"校核报告","scoring":"计分细则","month_index":"十干十二月",
       "source_check":"网页对读","unmatched":"待核差异","ziping_zhenquan":"子平真诠",
       "ditiansui_chanwei":"滴天髓阐微","qiongtong_baojian":"穷通宝鉴",
       "sanming_tonghui":"三命通会","yuanhai_ziping":"渊海子平"}
data={}
for index,(key,name) in enumerate(NAMES.items()):
    text=(REF/(key+".md")).read_text(encoding="utf8")
    if index<5:
        text=markdown(text,extensions=["tables"])
        text=re.sub(r'href="([a-z_]+)\.md(?:#L(\d+))?"',
                    lambda m:'href="#'+m[1]+('/'+m[2] if m[2] else '')+'"',text)
        text=text.replace('href="https://','target="_blank" rel="noopener noreferrer" href="https://')
    else:
        text=text.splitlines()
    data[key]={"title":name,"text":text}
page="""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>八字评分 · 五书对读</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f2f6f6;color:#132f43;font:16px/1.9 "PingFang SC",sans-serif}
main{max-width:1240px;margin:auto;display:grid;grid-template-columns:244px minmax(0,1fr);gap:32px;padding:32px}
aside{position:sticky;top:20px;align-self:start;max-height:95vh;overflow:auto}
h1,h2,h3,header{font-family:"Songti SC",serif;line-height:1.45}h1,header{font-size:28px;margin:0 0 22px;font-weight:700}h2{margin-top:38px;font-size:23px}
article{background:white;padding:38px 5%;border-radius:15px;overflow-wrap:anywhere;min-width:0}
a{color:#006d64;text-underline-offset:4px}nav a{display:block;padding:3px 10px;border-radius:6px;text-decoration:none}
nav a.active{background:#132f43;color:white}nav a:nth-child(6){border-top:1px solid #d1dcdc;margin-top:12px;padding-top:9px}
input,select,button{width:100%;font:inherit;padding:5px 8px;border-radius:6px;border:1px solid #cad6d6;background:white;color:#132f43;margin:6px 0}
button{cursor:pointer}form{margin-top:16px}small{color:#637985}table{border-collapse:collapse;font-size:14px;display:block;overflow:auto}
td,th{padding:8px;border:1px solid #cedddd;vertical-align:top}th{background:#edf4f4;text-align:left}
.hit{background:#fceebf;scroll-margin-top:20vh}.num{display:inline-block;margin-right:12px;color:#75888b;text-decoration:none;font:12px Menlo,monospace}
p{margin:.7em 0}.result{display:block;border-bottom:1px solid #d1dcdc;padding:12px 0;text-decoration:none}
@media(max-width:780px){main{display:block;padding:12px}aside{position:static;max-height:none}nav{display:grid;grid-template-columns:repeat(3,1fr);font-size:13px}nav a:nth-child(6){border:none;margin:0;padding:3px 10px}header{margin:0}article{padding:22px 14px}h1{font-size:23px}form{display:flex;gap:6px;margin-top:6px}button{width:100px;flex-shrink:0}input{min-width:0}}
</style>
<main><aside><header>五书对读</header><nav></nav><form><input aria-label="五书原文检索" placeholder="如 伤官见官" required><button>搜五书</button></form><select aria-label="跳到篇章" hidden></select><small>V2.2　按仓库原字查找<br>点行号可定位原段</small></aside><article></article></main>
<script>
const data=CONTENTS,nav=document.querySelector('nav'),view=document.querySelector('article'),sel=document.querySelector('select')
function item(t,s,cls=''){let a=document.createElement(t);a.textContent=s;a.className=cls;return a}
for(const [k,d] of Object.entries(data)){let a=item('a',d.title);a.href='#'+k;nav.append(a)}
function render(){
 let [k,n]=location.hash.slice(1).split('/'),d=data[k]
 if(!d&&!['search'].includes(k)){k='review';d=data[k]}
 for(const a of nav.children)a.classList.toggle('active',a.hash==='#'+k)
 view.replaceChildren();sel.hidden=true;window.scrollTo(0,0)
 if(k==='search'){
  const q=decodeURIComponent(n||'');if(!q)return
  const title=item('h1','检索');view.append(title);let count=0
  for(const [key,b] of Object.entries(data)){
   if(!Array.isArray(b.text))continue
   let heading=''
   b.text.forEach((s,i)=>{
    if(s.startsWith('#'))heading=s.replace(/^#+ */,'')
    const idx=s.indexOf(q);if(idx<0)return
    count++
    const a=item('a',b.title+' · '+heading+' · 第 '+(i+1)+' 行','result')
    a.append(item('p',s.slice(Math.max(0,idx-45),idx+q.length+55)))
    a.href='#'+key+'/'+(i+1);view.append(a)
   })
  }
  title.textContent='“'+q+'” · '+count+' 行命中'
  view.append(item('small','点击任一条回到全文。原字检索不自动转换异体字，跨行文字请分别查找。'))
 }else if(typeof d.text==='string'){view.innerHTML=d.text}
 else{
  sel.hidden=false;sel.replaceChildren(new Option('跳到篇章',''))
  const frag=document.createDocumentFragment()
  d.text.forEach((s,i)=>{
   if(!s.trim())return
   const h=s.startsWith('#'),p=item(h?'h2':'p',''),a=item('a',i+1,'num')
   a.href='#'+k+'/'+(i+1);p.append(a,document.createTextNode(s.replace(/^#+ */,'')))
   if(h)sel.add(new Option(s.replace(/^#+ */,''),a.hash))
   if(+n===i+1)p.className='hit'
   frag.append(p)
  })
  view.append(frag);document.querySelector('.hit')?.scrollIntoView()
 }
 if(innerWidth<781&&!view.querySelector('.hit'))view.scrollIntoView()
}
sel.onchange=()=>{if(sel.value)location.hash=sel.value}
document.querySelector('form').onsubmit=e=>{e.preventDefault();location.hash='search/'+encodeURIComponent(document.querySelector('input').value.trim())}
window.onhashchange=render
render()
</script></html>"""
(ROOT/"五书原文与评分校核.html").write_text(page.replace("CONTENTS",json.dumps(data,ensure_ascii=False).replace("</","<\\/")),encoding="utf8")
