"""Find a composition first, then select a compatible visual reference if installed."""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

PROFILES = ('weekly', 'research', 'banner', 'classic')


def load(root, name):
    return json.loads((root/'references'/name).read_text(encoding='utf-8'))


def normal(s):
    return re.sub(r'[\s、，,。；;／/＋+：:（）()·\-—]+', '', unicodedata.normalize('NFKC', s).casefold())


def relevance(phrase, pattern):
    """Prefer intent phrases over words that merely occur in a page caption."""
    if not phrase:
        return 1, []
    if phrase == normal(pattern['id']):
        return 1000, [pattern['id']]
    seen = []
    rank = 0
    for weight, terms in [(65, pattern['primary_terms']), (42, [pattern['title']]), (32, pattern['tags'])]:
        for term in terms:
            keyword = normal(term)
            if not keyword:
                continue
            if phrase == keyword:
                value = weight + 60
            elif len(keyword) >= 2 and keyword in phrase:
                # When the request also names a concrete relation, prefer it over the genre.
                broad = {'技术路线', '研究内容', '总体架构', '研究背景', '研究成果', '流程图', '图文', '方法流程', '研究任务', '总体框架', '周报', '论文汇报', '目标', '进展', '分工', '指标'}
                value = weight + min(len(keyword), 12) * 2 - (24 if keyword in broad else 0)
            elif len(phrase) >= 2 and phrase in keyword:
                value = weight // 2
            else:
                continue
            rank = max(value, rank)
            if term not in seen:
                seen.append(term)
    return rank + min(6, 2*max(0, len(seen)-1)), seen


def search(root, query='', profile=None, limit=12, *, adapt=False, patterns_only=False):
    root = Path(root)
    if limit <= 0:
        return []
    q = normal(query)
    patterns = load(root, 'layout-patterns.json')['patterns']
    visual = not patterns_only and (root/'references/catalog.json').is_file()
    if visual:
        by_id = {v['id']: v for v in load(root, 'catalog.json')['examples']}
        links = load(root, 'source-links.json')
    result = []
    for pat in patterns:
        score, match = relevance(q, pat)
        if visual:
            candidates = [by_id[i] for i in links[pat['id']]]
        else:
            candidates = [pat]
        for pos, row in enumerate(candidates):
            cross = bool(profile and (row['profile'] != profile if visual else profile not in pat['profiles']))
            if cross and not adapt:
                continue
            rank, reason = score, list(match)
            if visual and q:
                # Source IDs and labels remain directly searchable without generic recipe boilerplate.
                if q == normal(row['id']):
                    rank, reason = 2000, [row['id']]
                elif q in [normal(x) for x in row['recipes']]:
                    rank, reason = 900, list(row['recipes'])
                elif not score and len(q) >= 2 and q in normal(row['title']):
                    rank, reason = 18, [row['title']]
                elif not score and len(q) >= 2 and any(q in normal(t) for t in row['tags']):
                    rank, reason = 10, [t for t in row['tags'] if q in normal(t)]
            if not rank:
                continue
            out = dict(row)
            out['match'] = reason
            out['layout_id'] = pat['id']
            out['layout_title'] = pat['title']
            out['adapt_profile'] = profile if cross else None
            if visual:
                for k in ('guidance', 'placement', 'zones', 'structure', 'components'):
                    out[k] = pat[k]
                for k, target in [('preview', 'preview_absolute'), ('native_file', 'native_absolute')]:
                    if row.get(k):
                        out[target] = str((root/row[k]).resolve())
            result.append(((-rank, cross, bool(row.get('warning')), pos, pat['id'], row['id']), out))
    result.sort(key=lambda pair: pair[0])
    unique = {}
    for _, item in result:
        unique.setdefault(item['id'], item)
        if len(unique) == limit:
            break
    return list(unique.values())


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--profile', choices=PROFILES)
    cli.add_argument('--query', default='')
    cli.add_argument('--limit', type=int, default=12)
    cli.add_argument('--adapt', action='store_true', help='Include structural references from other families, labelled with the target profile.')
    cli.add_argument('--patterns', action='store_true', help='Return shared recipes instead of source pages.')
    cli.add_argument('--brief', action='store_true', help='Omit detailed body coordinates and auxiliary tags.')
    args = cli.parse_args()
    rows = search(Path(__file__).resolve().parents[1], args.query, args.profile, args.limit,
                  adapt=args.adapt, patterns_only=args.patterns)
    if args.brief:
        selected = {'id', 'profile', 'profiles', 'components', 'layout_id', 'layout_title', 'placement', 'guidance',
                    'preview_absolute', 'native_absolute', 'native_slide', 'adapt_profile', 'warning'}
        rows = [{k:v for k,v in r.items() if k in selected} for r in rows]
    print(json.dumps(rows, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
