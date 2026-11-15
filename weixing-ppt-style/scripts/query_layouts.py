"""Search the installed visual catalog or the public text-only layout index."""
import argparse
import json
import sys
from pathlib import Path

# These expressions describe the same visual purpose across the two catalogs.
# IDs remain distribution-local; they must never be translated by number.
ALIASES = {
    '科学证据': ['多图证据', '定量验证', '科学证据', '实验结果'],
    '实验结果': ['多图证据', '定量验证', '科学证据', '结果'],
    '总体架构': ['总体架构', '系统', '分层', '技术方案'],
    '参数解析': ['工序', '结构属性', '属性', '技术路线'],
    '区域映射': ['结构属性', '属性', '技术路线', '数据流'],
    '依赖树': ['分支', '双技术树', '技术路线'],
    '反馈': ['知识', '交互', '反馈', '技术路线'],
    '已有基础': ['工作基础', '平台', '基础'],
    '时间计划': ['进度', '计划', '甘特', '里程碑'],
}


def search(root, query='', profile=None, limit=12):
    catalog = root / 'references/catalog.json'
    visual = catalog.is_file()
    if not visual:
        catalog = root / 'references/layout-patterns.json'
    data = json.loads(catalog.read_text(encoding='utf-8'))
    rows = data['examples'] if visual else data['patterns']
    terms = query.casefold().split()
    ranked = []
    for row in rows:
        profiles = [row['profile']] if visual else row['profiles']
        if profile and profile not in profiles:
            continue
        parts = [row.get(k, '') for k in ('id', 'title', 'use', 'structure', 'guidance')]
        parts += row.get('tags', []) + row.get('recipes', [])
        haystack = ' '.join(parts).casefold()
        score = 0
        for term in terms:
            if term in haystack:
                score += 4
            else:
                score += 2 * any(alias.casefold() in haystack for alias in ALIASES.get(term, []))
        if terms and not score:
            continue
        result = dict(row)
        if visual:
            result['preview_absolute'] = str(root / row['preview'])
            if row.get('native_file'):
                result['native_absolute'] = str(root / row['native_file'])
        ranked.append((score, bool(row.get('warning')), row['id'], result))
    ranked.sort(key=lambda entry: (-entry[0], entry[1], entry[2]))
    return [entry[3] for entry in ranked[:max(0, limit)]]


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--query', default='')
    parser.add_argument('--profile', choices=['weekly', 'research', 'banner', 'classic'])
    parser.add_argument('--limit', type=int, default=12)
    args = parser.parse_args()
    rows = search(Path(__file__).resolve().parents[1], args.query, args.profile, args.limit)
    print(json.dumps(rows, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
