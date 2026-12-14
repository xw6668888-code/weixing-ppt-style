"""Build a standalone, offline layout guide. Private links require explicit opt-in."""
import argparse
import json
import os
from pathlib import Path
from html import escape as esc
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
NAMES = {"research":"研究答辩", "weekly":"科研周报", "classic":"清浅申报", "banner":"科技横幅"}
HEAD = """<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>科研汇报 · 版式图册</title>
<style>
*{box-sizing:border-box}body{font:16px/1.7 "Microsoft YaHei",sans-serif;color:#182e46;margin:0}
main,header,nav>div{max-width:1280px;margin:auto;padding:0 4%}
header{padding-top:36px;padding-bottom:14px}h1,h2,p{margin:0 0 12px}
h1{font-size:clamp(25px,4vw,37px);letter-spacing:.04em;line-height:1.35;color:#153a6f}
b{color:#b5422a;font-weight:bold;font-size:14px;letter-spacing:.07em}
nav{background:#eef4fa;position:sticky;top:0;z-index:2;border-bottom:1px solid #c6d6e8}
nav>div{display:flex;align-items:center;gap:10px;flex-wrap:wrap;padding-block:13px}
input,select,button{padding:8px 12px;font:inherit;color:#193e71;border:1px solid #b6c6da;
background:white;border-radius:4px}input{min-width:140px;flex:1}button{cursor:pointer}
button:hover{background:#173f75;color:white}#count{font-size:14px}a{color:#185a9c}
article{padding-block:30px 35px;border-top:1px solid #cadaeb;scroll-margin-top:82px}
article:first-of-type{border:none}article:last-child{padding-bottom:80px}
h2{font-size:23px;line-height:1.4}h2 a{text-decoration:none;margin-right:10px;color:#256191}
section{display:grid;grid-template-columns:1.19fr 1fr;gap:4%;align-items:center}
.grid{aspect-ratio:2.06;position:relative;container-type:inline-size}
.grid span{position:absolute;display:grid;place-items:center;text-align:center;
font-size:2.82cqw;line-height:1.2;border:1px solid #899fb7;font-weight:600;background:#fff}
.grid .t{background:#e7f2fc;border-color:#c1d6eb}.grid .v,.grid .s{background:#224e87;color:white;border:0}
.grid .v{writing-mode:vertical-rl;letter-spacing:.05em;font-size:2.62cqw}
.grid .a{color:#2463a2;border:none;font-size:4.2cqw}
aside p:first-child{color:#164c7e;font-weight:bold}small{color:#526c86;display:block}
.gallery{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(245px,100%),1fr));gap:19px;margin-top:18px}
figure{margin:0;max-width:570px}img{display:block;width:100%;border:1px solid #c0cdd9}
a:hover img{outline:2px solid #1d66b5}figcaption{font-size:14px;line-height:1.6;margin-top:6px}
#empty{padding:36px 0}summary{cursor:pointer;color:#185a9c;margin-top:14px}
@media(max-width:800px){section{display:block}aside{margin-top:14px}nav{position:static}article{scroll-margin-top:0}}
@media print{nav{display:none}article{break-inside:avoid}*{print-color-adjust:exact}}
</style><body><header><b>WEIXING PPT　/　03</b><h1>科研汇报 · 版式图册</h1>"""
END = r"""</main><script>
const $=q=>document.querySelector(q), rows=[...document.querySelectorAll("article")];
function filter(){
 const key=$("#search").value.trim().toLowerCase().split(/\s+/), fam=$("#profile").value;
 let n=0;
 for(const row of rows){
  const all=(row.dataset.keys+" "+row.textContent).toLowerCase();
  row.hidden=!(key.every(w=>all.includes(w))&&row.dataset.families.includes(fam));
  if(!row.hidden)n++;
  for(const item of row.querySelectorAll("figure"))item.hidden=!!fam&&item.dataset.family!==fam;
 }
 $("#count").textContent=n+" / "+rows.length+" 种构图";$("#empty").hidden=n>0;
}
function first(){filter();window.scrollTo(0,0)}
$("#search").addEventListener("input",first);$("#profile").onchange=first;
$("#reset").onclick=()=>{$("#search").value="";$("#profile").value="";first()};
filter();
</script></body></html>"""


def load(file):
    return json.loads((ROOT / 'references' / file).read_text('utf-8'))


def asset(relative, output):
    path = (ROOT / relative).resolve()
    if not path.is_file() or (ROOT / 'assets') not in path.parents:
        raise ValueError('Missing or unsafe asset')
    try:
        return quote(Path(os.path.relpath(path, output.parent)).as_posix())
    except ValueError:
        return path.as_uri()


def example(row, out):
    url = asset(row['preview'], out)
    link = ''
    if row.get('native_file'):
        src = asset(row['native_file'], out)
        link = f' · <a href="{src}">摘录第 {int(row["native_slide"])} 页</a>'
    return (f'<figure data-family="{esc(row["profile"])}"><a href="{url}" target="_blank" rel="noopener">'
            f'<img loading="lazy" src="{url}" alt="{esc(row["title"])}"></a><figcaption>'
            f'{esc(row["id"])} · {NAMES[row["profile"]]}{link}<br>{esc(row["use"])}'
            f'<small>{esc(row.get("warning") or "")}</small></figcaption></figure>')


def build(out, examples=False):
    patterns = load('layout-patterns.json')['patterns']
    lookup, links = {}, {}
    extra = '按内容或家族筛选，点击编号可定位构图。'
    if examples:
        lookup = {r['id']: r for r in load('catalog.json')['examples']}
        links = load('source-links.json')
        extra = f'含 {len(lookup)} 页本机参考，点击缩略图放大。摘录页码对应本机摘录文件。请勿外传含原页的版本。'
    yield HEAD + f'<p>{extra}<br>示意区域按正文宽高换算。按真实对象数调整分组，分支、反馈和图上定位线需要单独绘制。</p></header>'
    yield '<nav><div><input aria-label="按内容检索" placeholder="搜索内容或关系，如 依赖树、局部放大、经费" id="search" type="search"><select id="profile" aria-label="外观家族"><option value="">全部家族</option>'
    for k,v in NAMES.items():
        yield f'<option value="{k}">{v}</option>'
    yield '</select><button id="reset">重置</button><span id="count" aria-live="polite"></span></div></nav><main><div id="empty" hidden>未找到匹配项。试试更短的词，或切换到全部家族。</div>'
    for r in patterns:
        tag = esc(r['id'])
        keys = esc(' '.join(r['primary_terms'] + r['tags'] + r['components']))
        fam = esc(' '.join(r['profiles']))
        yield f'<article id="{tag}" data-keys="{keys}" data-families="{fam}"><h2><a href="#{tag}">{tag}</a>{esc(r["title"])}</h2><section><div class="grid">'
        for x,y,w,h,role,label in r['zones']:
            if role not in ('s','t','v','b','a') or not (0<=x<x+w<=100 and 0<=y<y+h<=100):
                raise ValueError(tag)
            yield f'<span class="{role}" title="横 {x}%　纵 {y}%　宽 {w}%　高 {h}%" style="left:{x}%;top:{y}%;width:{w}%;height:{h}%">{esc(label)}</span>'
        yield '</div><aside>' + ''.join(f'<p>{esc(r[key])}</p>' for key in ('structure','placement','guidance'))
        yield '<small>' + ' · '.join(NAMES[k] for k in r['profiles']) + '　/　组件 ' + esc('、'.join(r['components'])) + '</small></aside></section>'
        if examples:
            yield '<div class="gallery">'
            for key in links[tag]:
                yield example(lookup[key],out)
            yield '</div>'
        yield '</article>'
    yield END


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',required=True,type=Path,help='New .html file')
    parser.add_argument('--examples',action='store_true',help='Include local links if the optional private catalog is installed')
    args=parser.parse_args()
    dest=args.out.resolve()
    if dest.suffix.lower()!='.html' or dest.exists():
        parser.error('Choose a new .html file')
    if args.examples and not (ROOT/'references/catalog.json').is_file():
        parser.error('Local examples unavailable. Omit --examples.')
    document='\n'.join(build(dest,args.examples))
    dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open('x',encoding='utf-8',newline='\n') as f:
        f.write(document)
    print(dest)


if __name__=='__main__':
    main()
