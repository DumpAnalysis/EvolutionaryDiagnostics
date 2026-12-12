"""Score externally collected E17 handoffs. No network, model calls or generated code."""
import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path

FIELDS = ['chain', 'arm', 'step', 'state', 'answers']
CASES = ('Identity missing', 'Late unknown', 'Interleaved with late unknown',
         'Masked interleaving', 'Unequal gaps with missing ID')
ARMS = {'plain', 'near', 'abstain', 'both', 'rediscovery'}


def reference():
    file = Path(__file__).resolve().parent / 'results' / 'windows.csv'
    with file.open(encoding='utf-8', newline='') as stream:
        verdicts = {row['Window']: row['Scoped'] for row in csv.DictReader(stream)}
    key = ''.join(verdicts[name] for name in CASES)
    if key != 'UYYUN':
        raise ValueError('The five-window reference panel has changed.')
    return key


def read_chains(path):
    chains = defaultdict(dict)
    group = {}
    with path.open(encoding='utf-8-sig', newline='') as stream:
        data = csv.DictReader(stream)
        if data.fieldnames != FIELDS:
            raise ValueError('Expected header ' + ','.join(FIELDS))
        for line, row in enumerate(data, 2):
            if None in row or None in row.values():
                raise ValueError(f'line {line}: wrong field count')
            name, arm, step, state, answers = [row[f].strip() for f in FIELDS]
            if not name or arm not in ARMS or group.setdefault(name, arm) != arm:
                raise ValueError(f'line {line}: missing chain or invalid/inconsistent arm')
            if not step.isdecimal() or int(step) in chains[name]:
                raise ValueError(f'line {line}: invalid or duplicate step')
            k = int(step)
            if state not in ('0', '1', '?'):
                raise ValueError(f'line {line}: invalid written state')
            if k == 0:
                if answers or state != ('0' if arm == 'rediscovery' else '1'):
                    raise ValueError(f'line {line}: check seed state and leave seed answers blank')
            elif len(answers) != 5 or set(answers) - set('YNU?'):
                raise ValueError(f'line {line}: expected five Y/N/U/? answers')
            chains[name][k] = (state, answers)
    if not chains:
        raise ValueError('No chains to score')
    for name, steps in chains.items():
        if len(steps) < 2 or sorted(steps) != list(range(len(steps))):
            raise ValueError(f'{name}: include the seed and consecutive steps from 1')
    if len(set(map(len, chains.values()))) != 1:
        raise ValueError('Use one fixed chain length per analysis. Preserve missing steps with ?.')
    return chains, group


def ratio(a, b):
    return f'{a}/{b} ({a/b:.1%})' if b else 'undefined (0 scored)'


def score(path):
    chains, group = read_chains(path)
    key = reference()
    totals = defaultdict(Counter)
    for name in sorted(chains):
        steps, arm = chains[name], group[name]
        counts = totals[arm]
        counts['chains'] += 1
        states = ''.join(steps[i][0] for i in range(len(steps)))
        counts['end' + states[-1]] += 1
        print(f'{name} [{arm}] states {states}')
        for k in range(1, len(steps)):
            pair = states[k-1:k+1]
            counts['unscored' if '?' in pair else pair] += 1
            answers = steps[k][1]
            available = len(answers) - answers.count('?')
            correct = sum(a == b for a, b in zip(answers, key))
            counts['tests'] += available
            counts['right'] += correct
            counts['missing'] += 5 - available
            print(f'  {k}: {pair}  replay {answers}  correct {correct}/{available} scored')
    print('Descriptive totals by arm. Steps within one chain can be dependent.')
    for arm, c in sorted(totals.items()):
        print(f"{arm}: chains {c['chains']}; final 1/0/? = {c['end1']}/{c['end0']}/{c['end?']}")
        print('  r =', ratio(c['11'], c['10'] + c['11']),
              ' g =', ratio(c['01'], c['00'] + c['01']),
              ' unresolved links =', c['unscored'])
        print('  replay agreement =', ratio(c['right'], c['tests']),
              ' missing responses =', c['missing'])
    return totals


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path, help='Coded chains, including each step-zero seed')
    try:
        score(parser.parse_args().csv)
    except (ValueError, OSError, csv.Error) as err:
        parser.error(str(err))
