"""Reconstruct the three example prompts and aggregate stored IDS-only losses."""
from collections import defaultdict
from pathlib import Path
from statistics import mean
import json


def tree(chars):
    op = next(chars)
    labels = {'⿰': ('left', 'right'), '⿾': ('mirror-left-right',)}
    if op == '人':
        return op
    return '(' + ', '.join(role + '=' + tree(chars) for role in labels[op]) + ')'


def prompts(ids):
    it = iter(ids)
    spatial = tree(it)
    if next(it, None) is not None or ids.count('人') != 2:
        raise ValueError('Expected a two-person example')
    base = ('Give a short English gloss for the whole graph.\n'
            'Unordered components: 人, 人\nComponent meanings: 人 = man\n'
            'Default orientation before any transformation: 人 faces left.')
    return dict(base=base, roles=base+'\nStructure: '+spatial,
                repeat=base+'\nStructure: (component=人, component=人)')


if __name__ == '__main__':
    groups = defaultdict(list)
    for line in Path(__file__).with_name('examples.jsonl').read_text(encoding='utf8').splitlines():
        row = json.loads(line)
        print(row['ids'], prompts(row['ids'])['roles'])
        groups[row['h']].append(row)
    for baseline in ['base', 'repeat']:
        gains = []
        for head, rows in groups.items():
            gain = sum(r['n'] * (r['loss_nats'][baseline] - r['loss_nats']['roles'])
                       for r in rows) / sum(r['n'] for r in rows)
            print(head, baseline, gain)
            gains.append(gain)
        print('Demo mean (nats):', mean(gains))
