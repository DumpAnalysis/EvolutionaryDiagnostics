"""Reproduce the calculations in Dmitry Vostokov's book Evolutionary Diagnostics.

OpenTask, December 2026. Version 4. ISBN-13 978-1-919135-21-2.

Run with Python 3.9 or later, standard library only. See README.md for scope.
"""
import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from itertools import combinations, product
from math import comb
from pathlib import Path


def save(name, header, rows):
    with (OUT / (name + '.csv')).open('w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(header)
        writer.writerows(rows)


def require(condition, info):
    if not condition:
        raise ValueError(f'Check failed for {info}')


def cadence(times):
    return any(all(9 <= b - a <= 11 for a, b in zip(times[k:k+3], times[k+1:k+4]))
               for k in range(len(times) - 3))


def per_emitter(events):
    groups = defaultdict(list)
    for t, label in events:
        groups[label].append(t)
    return any(cadence(times) for times in groups.values())


def completions(trace):
    # All already observed identities are available from the beginning.
    # Use one canonical ordering for fresh labels to avoid duplicate partitions.
    known = list(dict.fromkeys(x for _, x in trace if x != '?'))

    def expand(i, prefix, added):
        if i == len(trace):
            yield prefix
            return
        t, x = trace[i]
        if x != '?':
            yield from expand(i+1, prefix + [(t, x)], added)
            return
        for a in known + added:
            yield from expand(i+1, prefix + [(t, a)], added)
        fresh = ('fresh', len(added))
        yield from expand(i+1, prefix + [(t, fresh)], added + [fresh])
    yield from expand(0, [], [])


def verdicts(events):
    times = [t for t, a in events]
    require(times == sorted(times), 'chronological order')
    observed = [(t, a) for t, a in events if a != '?']
    missing = len(observed) < len(events)
    counts = Counter(per_emitter(c) for c in completions(events))
    scoped = 'U' if len(counts) == 2 else ('Y' if counts[True] else 'N')
    # Treat '?' as one distinct, new emitter. It is an admissible completion here.
    binary = lambda x: 'Y' if x else 'N'
    port = binary(per_emitter(events))
    require((scoped != port) == (scoped == 'U'), 'admissible default')
    # Table 22 looks for a *globally* consecutive block of four observed labels.
    obvious = any(len({a for _, a in block}) == 1 and block[0][1] != '?'
                  and cadence([t for t, a in block])
                  for block in (events[k:k+4] for k in range(len(events)-3)))
    first_id = 'U' if missing else scoped
    first_cadence = 'Y' if obvious else first_id
    results = (binary(cadence(times)), scoped, port, first_cadence, first_id,
               binary(per_emitter(observed)))
    return results, counts[True], counts[False]


def replay():
    # Table 4 expects pooled, scoped, port. Table 22 expects cadence, ID, scoped.
    examples = [
        ('One emitter', '0 A, 10 A, 20 A, 30 A', 'YYY', 'YYY'),
        ('Four emitters', '0 A, 10 B, 20 C, 30 D', 'YNN', ''),
        ('Unequal gaps', '0 A, 10 A, 22 A, 31 A', 'NNN', ''),
        ('Interleaved', '0 A, 5 B, 10 A, 20 A, 30 A', 'NYY', ''),
        ('Identity missing', '0 ?, 10 ?, 20 ?, 30 ?', 'YUY', 'UUU'),
        ('Partly missing', '0 A, 10 ?, 20 A, 30 A', 'YUN', ''),
        ('Late unknown', '0 A, 10 A, 20 A, 30 A, 60 ?', '', 'YUY'),
        ('Interleaved with late unknown', '0 A, 5 B, 10 A, 20 A, 30 A, 60 ?', '', 'UUY'),
        ('Masked interleaving', '0 A, 5 ?, 10 A, 20 A, 30 A', '', ''),
        ('Unequal gaps with missing ID', '0 A, 10 ?, 22 A, 31 A', '', ''),
    ]
    names = ('Pooled', 'Scoped', 'Port', 'Cadence first', 'Identity first', 'Drop')
    rows, values = [], {}
    for name, description, t4, t22 in examples:
        events = [(int(t), a) for t, a in (s.split() for s in description.split(','))]
        answers, yes, no = verdicts(events)
        values[name] = answers
        if t4:
            require(''.join(answers[:3]) == t4, ('Table 4', name))
        if t22:
            require(''.join(answers[i] for i in [3, 4, 1]) == t22, ('Table 22', name))
        rows.append((name, description, t4, t22, *answers, yes, no))
    save('windows', ['Window','E17 records','Table 4 published','Table 22 published',
                     *names,'Positive partitions','Negative partitions'], rows)
    panel_names = ['Identity missing','Late unknown','Interleaved with late unknown']
    panel = [values[s] for s in panel_names]
    label = dict(Y='Yes', U='Unknown', N='No')
    save('table_23', ['Window',*names],
         [[case,*[label[x] for x in values[case]]] for case in panel_names])
    # If an independent source confirms A as the only possible emitter,
    # assigning all missing values a new label is no longer admissible.
    sole_a = [(0,'A'),(10,'A'),(20,'A'),(30,'A')]
    require(per_emitter(sole_a) and values['Partly missing'][2]=='N','sole-emitter limit')
    signatures = [''.join(v) for v in zip(*panel)]
    require(signatures == ['YYN', 'UYY', 'YYY', 'UYU', 'UUU', 'NYY'], signatures)
    require(''.join(values['Masked interleaving']) == 'NUYUUY', 'mask')
    require(''.join(values['Unequal gaps with missing ID']) == 'NNNUUN', 'negative')
    require(len(set(signatures)) == len(names), 'distinct signatures')
    # A finite check on the supplied data. See the written proof for general minimality.
    # Each row of Table 23 separates one of the three necessary pairs on p. 116.
    def separations(answers):
        _, scoped, port, cadence_first, identity_first, _ = answers
        return (port != scoped, cadence_first != identity_first, cadence_first != scoped)
    require(all(sum(separations(a)) <= 1 for a in values.values()), 'three disjoint cases')
    require([separations(a) for a in panel] == [(True, False, False),
                                                 (False, True, False),
                                                 (False, False, True)], 'Table 23 witnesses')
    for a, b in combinations(values.values(), 2):
        require(len(set(zip(a, b))) < len(names), 'two-window test')
    require(rows[4][-2:] == (1, 14), 'four missing identities')
    # A default in the set of admissible completions agrees on all definite cases.
    t4 = [values[n] for n, _, codes, _ in examples if codes]
    require(sum(s[1] == s[2] for s in t4)==4 and
            sum(s[1]=='U' for s in t4)==2, 'agreement and abstention')
    print('Tables 4, 22 and 23 match. Three-window signatures:', *signatures)


def finite():
    # Exact rational probabilities, no Monte Carlo. The child pool is replaced at each step.
    rows = []
    for weight in [1, 2]:
        for keep in [F(1), F(3, 4)]:
            prob = keep * F(weight, 7+weight)
            rows.append([weight, str(keep), str(prob), str(8*prob), float((1-prob)**8)])
    require([f'{row[-1]:.2%}' for row in rows] == ['34.36%','45.50%','13.39%','23.26%'],
            'Table 10')
    save('one_step', ['Carrier weight','Retention','Probability','Expected count','Loss probability'], rows)
    n = 8
    matrix = []
    for i in range(n+1):
        u = F(3*i, 2*(n+i))
        matrix.append([comb(n,j)*u**j*(1-u)**(n-j) for j in range(n+1)])
        require(sum(matrix[i]) == 1, 'transition row')
    rows, summary = [], []
    for start in [1, 2, 4, 6, 8]:
        p = F(start, n)
        d = [F(i == start) for i in range(n+1)]
        for t in range(11):
            require(sum(d) == 1, 'finite total')
            mean = sum(i*d[i] for i in range(n+1))/n
            rows.append([start,t,float(p),float(d[0]),float(mean),*[float(x) for x in d]])
            if start in (2,4,6) and t in (1,5,10):
                expect = {2:['30.0%','44.2%','49.1%'],4:['50.0%']*3,6:['64.3%','52.3%','50.3%']}
                require(f'{float(p):.1%}' == expect[start][(1,5,10).index(t)], 'Table 9')
            if t == 1:
                loss_first = d[0]
            if t == 10 and start in (1,4):
                result = [f'{float(v):.2%}' for v in (p,mean,loss_first,d[0])]
                expected = {1:['47.53%','20.89%','23.26%','56.42%'],
                            4:['50.00%','36.67%','0.39%','24.29%']}
                require(result == expected[start], 'Table A1')
                summary.append([f'{start} of 8', *result])
            if t in (1,10) and start in (1,4):
                print(f'Start {start}/8, handoff {t}: large share {float(p):.4%}, '
                      f'loss {float(d[0]):.4%}, finite mean share {float(mean):.4%}')
            p = F(3,2)*p/(1+p)
            d = [sum(d[i]*matrix[i][j] for i in range(n+1)) for j in range(n+1)]
    save('table_A1', ['Start','Large population at handoff 10','Mean share at handoff 10',
                      'Loss by handoff 1','Loss by handoff 10'], summary)
    require(min(matrix[s][0] for s in range(1,n+1))==F(1,4)**8,'uniform loss bound')
    save('drift', ['Initial carriers','Handoff','Large population share','Loss by this handoff',
                   'Expected finite share'] + [f'P(K={i})' for i in range(n+1)], rows)


def feedback():
    expected = {
        0: ('25.00%', '25.00%', '25.00%'),
        1: ('29.41%', '27.63%', '27.63%'),
        2: ('34.72%', '29.58%', '30.04%'),
        3: ('40.80%', '30.74%', '32.18%'),
        4: ('47.39%', '31.05%', '34.02%'),
        5: ('54.14%', '30.55%', '35.58%'),
        6: ('60.65%', '29.31%', '36.86%'),
        7: ('66.59%', '27.47%', '37.90%'),
        8: ('71.76%', '25.17%', '38.73%'),
        9: ('76.08%', '22.60%', '39.39%'),
        10: ('79.59%', '19.93%', '39.91%'),
    }
    rows = []
    with localcontext() as ctx:
        ctx.prec = 64
        for r in [D('0.75'), D('1')]:
            p = q = fixed = q0 = D('0.25')
            for t in range(201):
                rows.append([r, t, f'{p:.15g}', f'{q:.15g}', f'{fixed:.15g}'])
                if r < 1 and t in expected:
                    require(tuple(f'{x:.2%}' for x in (q,p,fixed)) == expected[t], ('Table 15',t))
                if t == 30 and r < 1:
                    require((f'{p:.2%}', f'{q:.2%}') == ('0.39%','92.44%'), 'handoff 30')
                if t == 200:
                    require((f'{p:.1%}',f'{q:.1%}') == (('0.0%','92.6%') if r < 1
                            else ('87.6%','100.0%')), 'long run to display precision')
                if t in (30, 200):
                    print(f'r={r}, t={t}: check {p:.7%}, logger {q:.7%}')
                p1 = r*p*(2-q)/(1+p*(1-q))
                q1 = q*(1+p)/(1+p*q)
                # Cross-multiply the odds identity to avoid division near q=1.
                require(abs(q1*(1-q)-q*(1+p)*(1-q1)) < D('1e-60'), 'logger odds')
                fixed = r*fixed*(2-q0)/(1+fixed*(1-q0))
                p, q = p1, q1
    save('feedback', ['Retention','Handoff','Check share','Logger share','Check with fixed logger share'],rows)


def handoffs():
    # One successor per parent. r and g are conditional probabilities.
    # This is a calculation under the model, not an experimental dataset.
    r = g = F(9,10)
    data = []
    for j in range(11):
        p = F(j,10)
        child = p*r+(1-p)*g
        require(child == g+(r-g)*p == F(9,10), 'equal conditional rates')
        data.append([float(p),float(r),float(g),float(child)])
    save('handoffs',['Parent carrier share','Retention','Acquisition',
                     'Next carrier share'],data)
    print('One-successor calculation verified for r = g = 0.9.')


def parsimony():
    tips = ('42a','42b','42e','198','206')
    base = dict(zip(tips, ('00000','10000','01000','10101','00011')))
    save('characters', ['Part','C','L','D','S','M'], [[a,*base[a]] for a in tips])
    rows = []
    for variant, data, cols, expected in [
        ('Table 20',base,range(5),(6,6)),
        ('Observed M only',dict(base, **{'206':'00010'}),range(5),(5,3)),
        ('Omit C',base,range(1,5),(4,3)),
        ('Set M for 42b',dict(base, **{'42b':'10001'}),range(5),(5,1)),
        ('Set L for 206',dict(base, **{'206':'01011'}),range(5),(6,1))]:
        scores = []
        for center in tips:
            others = [a for a in tips if a != center]
            for partner in others[1:]:
                a, b = others[0], partner
                c, d = [t for t in others if t not in (a,b)]
                steps = []
                for col in cols:
                    x, y, z, w, m = [int(data[i][col]) for i in (a,b,c,d,center)]
                    costs = [(x!=l)+(y!=l)+(z!=r)+(w!=r)+(m!=mid)+(l!=mid)+(r!=mid)
                             for l,mid,r in product(range(2),repeat=3)]
                    steps.append(min(costs))
                scores.append([variant,center,a,b,c,d,sum(steps)])
        best = min(row[-1] for row in scores)
        winners = [row for row in scores if row[-1]==best]
        require(len(scores)==15 and (best,len(winners))==expected, variant)
        sets = [{frozenset(row[2:4]),frozenset(row[4:6])} for row in winners]
        common = set.intersection(*sets)
        if variant == 'Table 20':
            require(not common and Counter(row[-1] for row in scores) == {6:6,7:9}, variant)
        elif variant == 'Observed M only':
            require(common == {frozenset(('42b','198'))}, variant)
        elif variant == 'Omit C':
            require(common == {frozenset(('198','206'))}, variant)
        elif variant == 'Set L for 206':
            require(common == {frozenset(('42b','198')),frozenset(('42e','206'))}
                    and winners[0][1] == '42a', variant)
        else:
            require(common == {frozenset(('42b','198')),frozenset(('42a','42e'))}, variant)
        rows.extend([*row, int(row[-1] == best)] for row in scores)
        print(f'{variant}: minimum {best}, {len(winners)} of 15 trees')
    save('trees', ['Coding','Central tip','Left 1','Left 2','Right 1','Right 2','Score','Best'],rows)


DATA = Path(__file__).resolve().parent / 'data'


def study_size():
    """Design for independent scored transmissions at known relative fitness."""
    from math import sqrt
    from statistics import NormalDist
    n, h = 8, 6 / 8
    z = NormalDist().inv_cdf(0.975)
    centre = (h + z * z / (2 * n)) / (1 + z * z / n)
    width = z * sqrt(h * (1 - h) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    lo, hi = centre - width, centre + width
    require((round(100 * lo), round(100 * hi)) == (41, 93), 'Wilson limits')
    print(f'Wilson 95% interval for 6 of 8: {lo:.4%} to {hi:.4%}')

    def tail(size, threshold, prob):
        return sum((comb(size, j) * prob**j * (1 - prob)**(size - j)
                    for j in range(threshold, size + 1)), F(0))

    rows, reached = [], {}
    for size in range(1, 41):
        k = next(x for x in range(0, size + 2)
                 if tail(size, x, F(1, 2)) <= F(1, 20))
        alpha = tail(size, k, F(1, 2))
        power = tail(size, k, F(3, 4))
        for goal in [80, 90]:
            if 100 * power >= goal:
                reached.setdefault(goal, (size, k))
        rows.append([size, k, f'{float(alpha):.10f}', f'{float(power):.10f}'])
    require(reached == {80: (23, 16), 90: (33, 22)}, 'minimum sample sizes')
    save('power', ['Independent handoffs', 'Minimum retained to reject',
                   'Size at r=0.50', 'Power at r=0.75'], rows)


def wait_index():
    """Check the 19-entry transcription. Links are citations, without a descent label."""
    with (DATA / 'wait_chain.csv').open(encoding='utf-8', newline='') as source:
        entries = list(csv.DictReader(source))
    codes = {entry['Part']: ''.join(entry[k] for k in 'CLDSM') for entry in entries}
    require(len(entries) == len(codes) == 19, 'index coverage')
    require(all(set(s) <= set('01?') for s in codes.values()), 'three-state coding')
    with (OUT / 'characters.csv').open(encoding='utf-8', newline='') as source:
        for tip, *vec in list(csv.reader(source))[1:]:
            require(codes[tip] == ''.join(vec), ('Table 20 coding', tip))
    links = [(row['Part'], earlier) for row in entries for earlier in row['Cites'].split()]
    require(len(links) == len(set(links)) == 22, 'in-index citations')
    require(all(a != b and b in codes for a, b in links), 'citation endpoints')
    require(len({a for a, _ in links}) == 17, 'entries with internal links')
    require(sum(s == '00000' for s in codes.values()) == 15, 'all-zero entries')
    save('citations', ['Citing part', 'Cited part'], links)
    distances = []
    for (a, x), (b, y) in combinations(codes.items(), 2):
        pairs = [(m, n) for m, n in zip(x, y) if '?' not in (m, n)]
        changes = sum(m != n for m, n in pairs)
        distances.append([a, b, changes, len(pairs),
                          f'{changes / len(pairs):.6f}' if pairs else ''])
    require(len(distances) == 171, 'pair count')
    require(sum(row[2] == 0 and row[3] == 5 for row in distances) == 105,
            'identical complete vectors')
    # Change just M for 42j. Keep the published table and distance file intact.
    require(codes['42j'] == '00000', '42j base coding')
    changed = dict(codes)
    changed['42j'] = changed['42j'][:4] + '1'
    zero_vectors = sum(vec == '00000' for vec in changed.values())
    tied = sum(a == b for a, b in combinations(changed.values(), 2))
    require((zero_vectors, tied) == (14, 91), '42j sensitivity')
    print('42j M = 1: 14 all-zero entries and 91 pairs at zero distance instead of 15 and 105.')
    save('distances', ['Part A', 'Part B', 'Differences', 'Compared', 'Proportion'], distances)
    print(f'{len(codes)} entries, {len(links)} citation links, {len(distances)} distances.')


def compare_history(pairs):
    """Distinguish a present relationship from structural agreement at first appearance."""
    categories = Counter(row['Directory'] for row in pairs)
    require(categories == {'linux': 9, 'network': 4, 'macos': 3, 'application': 3,
                           'web': 2}, 'directory counts')
    dates = Counter(row['Child date vs source'] for row in pairs)
    require(dates == {'earlier': 1, 'same': 5, 'later': 15}, 'declared dates')
    declarations = {(row['Source token'], row['Child token']) for row in pairs}
    undirected = {frozenset(pair) for pair in declarations}
    mutual = {(a, b) for a, b in declarations if (b, a) in declarations}
    require(len(declarations) == 21 and len(undirected) == 20 and len(mutual) == 2,
            'one reciprocal pair')
    first = {}
    counts = Counter()
    for row in pairs:
        parent, child = row['Source token'], row['Child token']
        src, new, declaration = (int(row[k]) for k in
                                 ('First source ID', 'First child ID', 'First declaration'))
        require(1 <= src <= 5332 and 1 <= new <= declaration <= 5332, 'revision range')
        require(parent != child, 'self-reference')
        for token, number in ((parent, src), (child, new)):
            require(first.setdefault(token, number) == number, 'inconsistent first ID')
        cells = [row[k] for k in ('Prior source blocks', 'Initial child blocks',
                                  'Initial matches')]
        if (parent, child) in mutual:
            require(row['Directory'] == 'web' and (row['Source blocks'], row['Child blocks'])
                    == ('0', '0') and declaration == max(src, new), 'reciprocal record')
            counts['reciprocal'] += 1
        elif declaration > new:
            counts['later_declaration'] += 1
        elif src == new:
            counts['simultaneous'] += 1
        else:
            require(src < new and declaration == new, 'source order')
            counts['ordered'] += 1
            old, initial, same = map(int, cells)
            require(0 <= same <= min(old, initial), 'initial counts')
            counts['with_source_blocks'] += int(old > 0)
            counts['blocks'] += old
            counts['matches'] += same
            if old == initial == 0:
                counts['later_matches'] += int(row['Exact matches'])
            continue
        require(cells == ['', '', ''], 'initial counts must be blank when excluded')
    require([counts[k] for k in ('reciprocal', 'later_declaration', 'simultaneous', 'ordered')]
            == [2, 7, 2, 10], 'ordered comparisons')
    require([counts[k] for k in ('with_source_blocks', 'blocks', 'matches', 'later_matches')]
            == [1, 2, 1, 2], 'historical matches')
    print('Outside Windows: 21 declarations, 20 distinct pairs, 1 reciprocal pair, 5 same-date cases.')
    print('Set aside 2 reciprocal declarations, 7 added later and 2 simultaneous IDs. Compare 10.')
    print('One comparison has prior source blocks, with 1 of 2 matching initially.')
    print('Two current matches were absent on both sides at first appearance.')


def sigma_summary():
    """Aggregate the frozen observations without reading any detection rule bodies."""
    with (DATA / 'sigma_pairs.csv').open(encoding='utf-8', newline='') as source:
        pairs = list(csv.DictReader(source))
    require(len({x['Child token'] for x in pairs}) == len(pairs) == 21, 'child count')
    require(len({x['Source token'] for x in pairs}) == 20, 'source count')
    counts = Counter()
    nblocks, matches = 0, 0
    for row in pairs:
        parent, child, exact = (int(row[k]) for k in
                                ['Source blocks', 'Child blocks', 'Exact matches'])
        require(0 <= exact <= min(parent, child), 'block counts')
        counts[(parent > 0, child > 0)] += 1
        counts['any'] += int(exact > 0)
        counts['all'] += int(exact == parent and parent > 0)
        matches += exact
        nblocks += parent
    rows = [('Source blocks matched', matches, nblocks),
            ('At least one exact match', counts['any'], counts[1, 1] + counts[1, 0]),
            ('All source blocks matched', counts['all'], counts[1, 1] + counts[1, 0]),
            ('Child has a block given source has one', counts[1, 1], counts[1, 1] + counts[1, 0]),
            ('Child has a block given source has none', counts[0, 1], counts[0, 1] + counts[0, 0])]
    require([r[1:] for r in rows] == [(3, 7), (3, 6), (2, 6), (4, 6), (2, 15)], 'snapshot')
    save('sigma', ['Comparison', 'Count', 'Denominator'], rows)
    print('Sigma outside Windows: 3 matches in 7 source blocks across 6 declarations.')
    compare_history(pairs)


def windows_history():
    """Recount the separate Windows sample on pp. 34–35 and the omission on p. 130."""
    with (DATA / 'sigma_windows.csv').open(encoding='utf-8', newline='') as source:
        rows = list(csv.DictReader(source))
    declarations = {(r['Source token'], r['Child token']) for r in rows}
    require(len(declarations) == len(rows) == 236, 'unique Windows declarations')
    children = Counter(child for _, child in declarations)
    require(len(children) == 217 and Counter(children.values()) == {1: 202, 2: 11, 3: 4},
            'Windows files by declared source count')
    require(len({p for p, _ in declarations}) == 207, 'distinct Windows sources')
    mutual = {(p, c) for p, c in declarations if (c, p) in declarations}
    require(len(mutual) == 84 and len({frozenset(pair) for pair in mutual}) == 42,
            'reciprocal Windows pairs')
    first = {}
    groups = Counter()
    measured = []
    for row in rows:
        p, c = row['Source token'], row['Child token']
        src, child, declared = (int(row[k]) for k in
                                ('First source ID', 'First child ID', 'First declaration'))
        require(p != c and 1 <= src <= 5332 and 1 <= child <= declared <= 5332,
                'Windows revision order')
        for token, at in ((p, src), (c, child)):
            require(len(token) == 16 and all(d in '0123456789abcdef' for d in token),
                    'Windows ID token')
            require(first.setdefault(token, at) == at, 'first Windows ID inconsistent')
        present = row['Source present before child']
        cells = [row[k] for k in ('Prior source blocks', 'Initial child blocks',
                                  'Initial matches')]
        if (p, c) in mutual:
            groups['reciprocal'] += 1
        elif declared > child:
            groups['added later'] += 1
        elif src == child:
            groups['simultaneous'] += 1
        else:
            require(src < child and declared == child, 'earlier Windows source required')
            groups['ordered'] += 1
            if present == 'no':
                require((src, child) == (1231, 2652) and cells == ['', '', ''],
                        'one source absent at revision 2651')
                groups['unavailable'] += 1
                continue
            require(present == 'yes', 'missing Windows availability flag')
            prior, initial, same = map(int, cells)
            require(0 <= same <= min(prior, initial), 'Windows block counts')
            measured.append((prior, initial, same))
            continue
        require(not present and cells == ['', '', ''], 'counts on an excluded declaration')
    require(groups == {'reciprocal': 84, 'added later': 62, 'simultaneous': 13,
                       'ordered': 77, 'unavailable': 1}, 'Windows history groups')
    require(len(measured) == 76, 'comparable Windows declarations')
    with_blocks = [r for r in measured if r[0] > 0]
    require(len(with_blocks) == 14 and sum(z > 0 for x, y, z in with_blocks) == 3 and
            sum(z == x for x, y, z in with_blocks) == 2, 'agreement by comparison')
    total, initial, matched = map(sum, zip(*measured))
    require((total, initial, matched) == (30, 26, 14), 'agreement by block')
    biggest = max(measured, key=lambda x: x[2])
    require(biggest == (12, 12, 12) and (matched - biggest[2], total - biggest[0]) == (2, 18),
            'omit the comparison with the most matches')
    print('Sigma Windows: 236 declarations in 217 files. 84 form 42 reciprocal pairs.')
    print('Set aside 84 reciprocal, 62 later and 13 simultaneous cases. Of 77, compare 76.')
    print('14 comparisons had source blocks. 3 matched at least one and 2 matched all.')
    print('14 of 30 blocks matched. Omit the largest comparison and 2 of 18 match.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path, default=Path('results'),help='CSV output directory')
    OUT = parser.parse_args().out
    OUT.mkdir(exist_ok=True,parents=True)
    replay()
    handoffs()
    finite()
    feedback()
    parsimony()
    study_size()
    wait_index()
    sigma_summary()
    windows_history()
    print('All checks passed.')
