"""Read-only, standard-library checks for editable PPTX slides. Findings are review prompts."""
import argparse
import json
import posixpath
import sys
import zipfile
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree as XML


@dataclass
class Item:
    id: str
    name: str
    kind: str
    geom: str
    text: str
    color: str
    dash: bool
    x: float
    y: float
    w: float
    h: float
    linked: tuple
    arrow: str
    rotated: bool

    @property
    def cx(self):
        return self.x + self.w / 2


def value(element, name, default=''):
    return element.get(name, default) if element is not None else default


def fill_color(props):
    if props is None:
        return ''
    for f in props:
        if f.tag.endswith('}noFill'):
            return ''
        if f.tag.endswith('}gradFill'):
            return 'gradient'
        if f.tag.endswith('}solidFill') and len(f):
            if value(f[0].find('{*}alpha'), 'val') == '0':
                return ''
            return value(f[0], 'val').upper()
    return ''


def objects(tree, transform, skip, parent_rot=False):
    """Walk groups, including their local child coordinate systems."""
    ox, oy, sx, sy = transform
    for e in tree:
        kind = e.tag.split('}')[-1]
        if kind not in ('sp', 'pic', 'cxnSp', 'grpSp', 'graphicFrame'):
            continue
        info = e.find('./*/{*}cNvPr')
        if value(info, 'hidden') in ('1', 'true'):
            continue
        props = e.find('{*}spPr')
        tr = e.find('./*/{*}xfrm') if kind != 'graphicFrame' else e.find('{*}xfrm')
        if tr is None:
            placeholder = e.find('./*/{*}nvPr/{*}ph')
            skip['layout_placeholder_geometry' if placeholder is not None else 'missing_geometry'] += 1
            continue
        off, ext = tr.find('{*}off'), tr.find('{*}ext')
        if off is None or ext is None:
            skip['unresolved_transform'] += 1
            continue
        x = ox + sx * int(off.get('x'))
        y = oy + sy * int(off.get('y'))
        w = sx * int(ext.get('cx'))
        h = sy * int(ext.get('cy'))
        rot = parent_rot or int(tr.get('rot', 0)) != 0
        if kind == 'grpSp':
            co, ce = tr.find('{*}chOff'), tr.find('{*}chExt')
            if co is None or ce is None or not int(ce.get('cx', 0)) or not int(ce.get('cy', 0)):
                skip['unresolved_group'] += 1
                continue
            ax, ay = w/int(ce.get('cx')), h/int(ce.get('cy'))
            tx = x-ax*int(co.get('x'))
            ty = y-ay*int(co.get('y'))
            flipped = any(tr.get(flag) in ('1', 'true') for flag in ('flipH', 'flipV'))
            yield from objects(e, (tx, ty, ax, ay), skip, rot or flipped)
            continue
        if rot:
            skip['rotated_geometry'] += 1
        g = value(e.find('./{*}spPr/{*}prstGeom'), 'prst')
        if kind == 'graphicFrame':
            g = 'table' if e.find('.//{*}tbl') is not None else 'chart' if e.find('.//{*}chart') is not None else 'other'
        dash = value(e.find('./{*}spPr/{*}ln/{*}prstDash'), 'val') not in ('', 'solid')
        linked = tuple(value(e.find('.//{*}'+tag), 'id') for tag in ('stCxn','endCxn'))
        ends = [value(e.find('./{*}spPr/{*}ln/{*}'+t), 'type', 'none') for t in ('headEnd','tailEnd')]
        arrow = ''.join(flag for flag,end in zip('ht',ends) if end != 'none')
        yield Item(value(info,'id'), value(info,'name'),kind,g,
                   ''.join(t.text or '' for t in e.findall('.//{*}t')).strip(),
                   fill_color(props),dash,x,y,w,h,linked,arrow,rot)


def geometry(items, ids):
    findings = []
    def flag(code, *objs):
        findings.append({'code':code,'ids':[z.id for z in objs],'at':[round(objs[0].x),round(objs[0].y)]})
    for a in items:
        if a.kind == 'cxnSp' and any(v and v not in ids for v in a.linked):
            flag('missing_endpoint_id', a)
        if a.rotated or a.kind != 'sp' or a.geom not in ('rect', 'roundRect') or min(a.w,a.h) < 48:
            continue
        for b in items:
            if b is a or b.rotated or b.kind!='sp':
                continue
            dx,dy = b.x-a.x,b.y-a.y
            # Overlay rectangles within a few pixels of an outside edge can cut the corner.
            if a.geom == 'roundRect' and b.geom == 'rect' and b.color and min(b.w,b.h)>6:
                across = abs(dx) <= 4 and abs(dx+b.w-a.w) <= 4 and b.h <= a.h*.60
                beside = abs(dy) <= 4 and abs(dy+b.h-a.h) <= 4 and b.w <= a.w*.60
                if (across and min(abs(dy),abs(dy+b.h-a.h))<=4) or (beside and min(abs(dx),abs(dx+b.w-a.w))<=4):
                    flag('square_band_on_round_frame',a,b)
            if not (a.dash and not a.color and b.text and b.h<=70 and 0.1*a.w<=b.w<=a.w+4
                    and b.y+4<a.y<b.y+b.h-4 and a.x-4<=b.x and b.x+b.w<=a.x+a.w+4):
                continue
            # A transparent text box may sit over a separate colored plaque.
            bg = [c for c in items if c is not a and not c.rotated and c.kind=='sp' and c.color
                  and c.x<=b.x+4 and c.x+c.w>=b.x+b.w-4 and c.y<=a.y<=c.y+c.h
                  and c.h<=max(72,b.h*1.65) and c.w<=a.w+6]
            layer = bg[-1] if bg else b
            if layer.color in ('','FFFFFF','FFF','WHITE','BG1','LT1'):
                flag('unbacked_dashed_heading',a,b)
            elif abs(layer.cx-a.cx)>max(4,a.w*.025):
                flag('offcentre_dashed_heading',a,b)
    return findings


def visible_terms(tree):
    # Include inherited placeholders even if geometry is unresolved. Skip hidden groups.
    for child in tree:
        if value(child.find('./*/{*}cNvPr'), 'hidden') in ('1', 'true'):
            continue
        if child.tag.endswith('}grpSp'):
            yield from visible_terms(child)
        elif child.tag.endswith(('}sp','}graphicFrame','}cxnSp')):
            for p in child.findall('.//{*}p'):
                yield ''.join(t.text or '' for t in p.findall('.//{*}t'))


def check_plan(items, expected, slide_text):
    flags = []
    problems = [t for t in expected.get('terms', []) if not any(''.join(t.split()) in ''.join(line.split()) for line in slide_text)]
    if problems:
        flags.append({'code':'missing_visible_terms','terms':problems})
    by_name = {}
    for it in items:
        by_name.setdefault(it.name, []).append(it.id)
    for key in expected.get('objects', []):
        if len(by_name.get(key,[]))!=1:
            flags.append({'code':'missing_or_ambiguous_object','name':key})
    visible_ids={it.id for it in items}
    links = set()
    for it in items:
        if it.kind!='cxnSp' or not all(it.linked) or not set(it.linked)<=visible_ids:
            continue
        if 't' in it.arrow:
            links.add(it.linked)
        if 'h' in it.arrow:
            links.add(it.linked[::-1])

    # Only confirm paths expressed as fully attached, directed native connectors.
    # Freehand, grouped and multi-segment routes must be viewed in the render.
    adj = {}
    rev = {}
    for u, v in links:
        adj.setdefault(u, set()).add(v)
        rev.setdefault(v, set()).add(u)
    for relation in expected.get('relations', []):
        if relation in ('branch', 'merge'):
            graph = adj if relation == 'branch' else rev
            ok = any(len(neighbours) >= 2 for neighbours in graph.values())
        elif relation == 'return':
            # Remove sources successively. Nodes on a cycle survive.
            degrees = {u: len(rev.get(u, set())) for u in set(adj) | set(rev)}
            ready = [u for u, degree in degrees.items() if not degree]
            while ready:
                u = ready.pop()
                for v in adj.get(u, set()):
                    degrees[v] -= 1
                    if not degrees[v]:
                        ready.append(v)
            ok = any(degrees.values())
        else:
            raise ValueError('Relations: branch, merge, return')
        if not ok:
            flags.append({'code':'unconfirmed_relation','relation':relation})
    for source, target in expected.get('edges', []):
        a,b=by_name.get(source,[]),by_name.get(target,[])
        if len(a)!=1 or len(b)!=1 or (a[0],b[0]) not in links:
            flags.append({'code':'unconfirmed_direct_arrow','from':source,'to':target})
    for requested in expected.get('evidence', []):
        if requested not in ('picture','table','chart'):
            raise ValueError('Evidence types: picture, table, chart')
        if not any((v.kind=='pic' if requested=='picture' else v.geom==requested) for v in items):
            flags.append({'code':'missing_native_evidence','expected':requested})
    return flags


def fingerprint(items):
    # Use the editable layout, not a count of items. Ignore normal headers and footers.
    return Counter((t.kind, t.geom, round(t.x/20),round(t.y/16),round(t.w/20),round(t.h/16))
                   for t in items if not t.rotated and 102<t.y<625 and t.w>30 and t.h>10)


def read_slides(z):
    doc=XML.fromstring(z.read('ppt/presentation.xml'))
    sz=doc.find('{*}sldSz')
    mapping={e.get('Id'):e.get('Target') for e in XML.fromstring(z.read('ppt/_rels/presentation.xml.rels'))}
    for entry in doc.find('{*}sldIdLst'):
        rel=next(val for k,val in entry.attrib.items() if k.endswith('}id'))
        path=posixpath.normpath(posixpath.join('ppt',mapping[rel])).lstrip('/')
        yield XML.fromstring(z.read(path)),(0,0,1280/int(sz.get('cx')),720/int(sz.get('cy')))


def inspect(path, plan=None):
    if plan is None:
        plan = {}
    if not isinstance(plan, dict):
        raise ValueError('Plan must be a JSON object with 1-based page keys')
    for page, checks in plan.items():
        if not isinstance(checks, dict):
            raise ValueError('Expected an object for page '+str(page))
        for field, values in checks.items():
            if field in ('intentional_blank','repeat_allowed'):
                valid = isinstance(values, bool)
            elif field == 'edges':
                valid = isinstance(values, list) and all(isinstance(edge,list) and len(edge)==2 and
                    all(isinstance(v,str) and v.strip() for v in edge) for edge in values)
            elif field in ('terms','relations','evidence','objects'):
                valid = isinstance(values,list) and all(isinstance(v,str) and v.strip() for v in values)
            else:
                valid = False
            if not valid:
                raise ValueError('Invalid plan field on page '+str(page)+': '+str(field))
    report = {'pages':[], 'review':[], 'skipped':{},
              'scope':'Structural clues only. Render to check actual fit, connector visibility, image meaning and style.'}
    skip = Counter()
    history = []
    repeated = {}
    with zipfile.ZipFile(path) as z:
        for n, (xml,trans) in enumerate(read_slides(z),1):
            tree=xml.find('.//{*}spTree')
            items=list(objects(tree,trans,skip))
            wanted=plan.get(str(n),{})
            ids={e.get('id') for e in tree.findall('.//{*}cNvPr')}
            findings=geometry(items, ids)
            slide_text=list(visible_terms(tree))
            findings+=check_plan(items, wanted, slide_text)
            if not wanted.get('intentional_blank') and not items:
                findings.append({'code':'empty_or_unresolved'})
            # Same full-width conclusion plus repeated header bands can conceal a uniform template
            # even when the interior text and node coordinates change between slides.
            bands = [i for i in items if i.color=='gradient' and i.geom in ('rect','roundRect')
                     and i.w>=100 and i.h>=70 and 100<i.y<570]
            footer = next((i for i in items if i.kind=='sp' and i.w>=900 and i.y>575 and
                           26<=i.h<=95 and i.color and not i.rotated),None)
            if footer and bands and not wanted.get('repeat_allowed') and not wanted.get('intentional_blank'):
                key=(round(footer.y/12),round(footer.w/24),footer.geom)
                repeated.setdefault(key,[]).append(n)
            sig=fingerprint(items)
            if sum(sig.values())>=6 and not wanted.get('repeat_allowed') and not wanted.get('intentional_blank'):
                for prev, other in reversed(history):
                    common=sum((sig & other).values())
                    ratio=2*common/(sum(sig.values())+sum(other.values()))
                    if ratio>=.78:
                        findings.append({'code':'similar_body','compare_with':prev,'similarity':round(ratio,2)})
                        break
            if not wanted.get('intentional_blank') and not wanted.get('repeat_allowed'):
                history.append((n,sig))
            report['pages'].append(dict(page=n,objects=len(items),pictures=sum(i.kind=='pic' for i in items),
                charts=sum(i.geom=='chart' for i in items),tables=sum(i.geom=='table' for i in items),
                connectors=sum(i.kind=='cxnSp' for i in items),finding_count=len(findings)))
            report['review'].extend(dict(page=n,**f) for f in findings)
    for key in plan:
        if not key.isdecimal() or str(int(key))!=key or not 1<=int(key)<=len(report['pages']):
            raise ValueError('Plan refers to an absent page: '+key)
    report['deck_review']=[{'code':'repeated_band_and_conclusion','pages':pages}
                           for pages in repeated.values() if len(pages)>=4]
    report['skipped']=dict(skip)
    return report


def main():
    if hasattr(sys.stdout,'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('deck',type=Path)
    parser.add_argument('--plan', type=Path, help='JSON object keyed by 1-based page number')
    parser.add_argument('--out', type=Path, help='Write a new JSON file')
    args=parser.parse_args()
    data=json.loads(args.plan.read_text('utf-8-sig')) if args.plan else None
    report=inspect(args.deck, data)
    if args.out:
        with args.out.open('x',encoding='utf-8') as fo:
            json.dump(report,fo,ensure_ascii=False,indent=2)
        print(f"{len(report['pages'])} pages, {len(report['review'])} page clues, {len(report['deck_review'])} deck clues. See {args.out}")
    else:
        print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
