"""用当前仓库的命例复算原局及六十运柱，可对照另一版本的快照。"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from statistics import median

BASE = Path(__file__).resolve().parents[1] / ".claude/skills/bazi-ziwei-report"


def audit(scripts):
    sys.path.insert(0, str(scripts.resolve()))
    from find_cases import group_cases
    from luck import CYCLE, luck_score
    from score import evaluate

    cases = json.loads((BASE / 'references/cases.json').read_text(encoding='utf8'))
    charts, _ = group_cases(cases)
    counts = Counter()
    rows = {}
    for pillars in sorted(charts):
        report = evaluate(pillars)
        q = report['quality']
        state = q['state']
        score = report['score']
        if 'special' not in report:
            a, b = report['dims'][:2]
            counts['发挥≤一级但配合满分'] += q['effect'] <= 1 and a['rows'][1]['points'] == 20
            counts['未成格且≥70'] += state == '未成格' and score >= 70
            counts['破格无救且≥70'] += state == '破格无救' and score >= 70
            counts['无根却列有情有力'] += b['rows'][0]['points'] == 0 and q['tier'] == '有情有力'
            counts['另有成格候选'] += state in ('未成格', '破格无救') and any(
                item['state'] in ('成格', '败中有成') for item in report['candidates'])
        changes = {}
        for gz in CYCLE:
            step = luck_score(report, gz)
            changes[gz] = step['change']
            counts['破格且净加分'] += step['structure']['event'] == '破格' and step['change'] > 0
        rows[''.join(pillars)] = dict(score=score, pattern=report['pattern'], changes=changes)
    print('有效去重原局', len(rows), '原局中位数', median(x['score'] for x in rows.values()),
          '运柱组合', len(rows) * len(CYCLE))
    for label, count in counts.items():
        print(label, count)
    return rows


def compare(old, new):
    if old.keys() != new.keys() or any(old[k]['changes'].keys() != new[k]['changes'].keys() for k in old):
        raise ValueError('两次检查的原局或大运集合不一致')
    diff = [v['score'] - old[k]['score'] for k, v in new.items()]
    print('上调', sum(x > 0 for x in diff), '下调', sum(x < 0 for x in diff), '不变', diff.count(0))
    print('取格或配合名称改变', sum(v['pattern'] != old[k]['pattern'] for k, v in new.items()))
    print('大运净加减改变', sum(delta != old[k]['changes'][gz]
          for k, v in new.items() for gz, delta in v['changes'].items()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scripts', type=Path, default=BASE / 'scripts', help='本地受信任版本的评分脚本目录')
    parser.add_argument('--save', type=Path, help='保存本次快照')
    parser.add_argument('--compare', type=Path, help='从 JSON 读取旧版快照')
    args = parser.parse_args()
    results = audit(args.scripts)
    if args.compare:
        compare(json.loads(args.compare.read_text(encoding='utf8')), results)
    if args.save:
        args.save.write_text(json.dumps(results, ensure_ascii=False), encoding='utf8')
