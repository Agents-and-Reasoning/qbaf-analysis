"""
Occurrence and size of nonmonotonic and (weak and strong) pseudo-nonmonotonic effects in random acyclic QBAGs.

For two configurations (general acyclic QBAGs and multitree-like QBAGs), the script generates GRAPHS_PER_SIZE
random QBAGs for every size in SIZES. In each QBAG, every argument has an indegree drawn uniformly from {0, 1, 2, 3}
(capped by the number of arguments that can be parents, see `generate_qbag`), every edge is an attack or a support with
probability 1/2, and initial strengths are drawn uniformly from [0, 1]. Every QBAG is evaluated under QE, DFQuAD,
SD-DFQuAD, EB, and EBT semantics, using QBAF-Py (https://github.com/TimKam/Quantitative-Bipolar-Argumentation).

For every contributor x, the initial strength of x is set to each value of a uniform grid on [0, 1], and the final
strengths of all arguments are recorded. Then:
* a nonmonotonic effect is counted for every topic t (reachable from x) whose final strength both rises and falls
  along the grid;
* a weak pseudo-nonmonotonic effect is counted for every pair of topics t, t' (at least one reachable from x) whose
  difference sigma(t) - sigma(t') both rises and falls along the grid;
* a strong pseudo-nonmonotonic effect is counted for every pair of topics t, t' whose ranking flips twice along the
  grid, i.e., sigma(t) - sigma(t') is positive, negative, and positive again (or negative, positive, negative).

Effect sizes:
* nonmonotonic and weak pseudo-nonmonotonic: min(largest rise, largest fall) of sigma(t), respectively
  sigma(t) - sigma(t'), along the grid, i.e., the curve rises by at least this amount and falls by at least this amount;
* strong pseudo-nonmonotonic: the largest d such that |sigma(t) - sigma(t')| >= d at three grid points with alternating
  signs (the smallest of the three gaps of the paper's Definition 3.1, maximized over the grid).
An effect is counted if its size exceeds EPS. As the grid is finite, the counts and sizes are lower bounds.

Usage:
    python random_qbag_effects.py                       # run everything (resumes from an existing results.csv)
    python random_qbag_effects.py --sizes 5:20 --graphs-per-size 10 --out test_results
    python random_qbag_effects.py --report-only         # recompute summary, plots, and report from results.csv
"""

import argparse
import csv
import io
import os
import random
import time
import zipfile
from multiprocessing import Pool

import numpy as np
import matplotlib
matplotlib.use('Agg')
matplotlib.rcParams['pdf.fonttype'] = 42  # embed TrueType fonts in the PDF figures
matplotlib.rcParams.update({'font.size': 20, 'axes.titlesize': 20, 'axes.labelsize': 20, 'xtick.labelsize': 18,
                            'ytick.labelsize': 18, 'legend.fontsize': 20, 'figure.labelsize': 20})
import matplotlib.pyplot as plt
import matplotlib.ticker
from qbaf import QBAFramework

SEMANTICS = {
    'QE': 'QuadraticEnergy_model',
    'DFQuAD': 'DFQuAD_model',
    'SD-DFQuAD': 'SquaredDFQuAD_model',
    'EB': 'EulerBased_model',
    'EBT': 'EulerBasedTop_model',
}
CONFIGS = {'general': 'General acyclic', 'multitree': 'Multitree-like'}
EFFECTS = {'nm': 'Nonmonotonic', 'weak': 'Weak pseudo-nonmonotonic', 'strong': 'Strong pseudo-nonmonotonic'}
EFFECT_SHORT = {'nm': 'Nonmonotonic', 'weak': 'Weak pseudo-NM', 'strong': 'Strong pseudo-NM'}  # figure labels
EPS = 1e-9
FIELDS = ['config', 'n', 'graph', 'semantics', 'edges', 'attacks', 'supports', 'mean_indegree',
          'nm_tested', 'nm_count', 'nm_max', 'nm_witness',
          'pairs_tested', 'weak_count', 'weak_max', 'weak_witness',
          'strong_count', 'strong_max', 'strong_witness', 'seconds']

# Categorical palette (validated for 5 series) and markers, so that semantics are not told apart by color alone.
COLORS = {'QE': '#2a78d6', 'DFQuAD': '#eb6834', 'SD-DFQuAD': '#1baf7a', 'EB': '#eda100', 'EBT': '#e87ba4'}
MARKERS = {'QE': 'o', 'DFQuAD': 's', 'SD-DFQuAD': '^', 'EB': 'D', 'EBT': 'v'}
# Effects use other palette slots than semantics; markers and line styles are the secondary encoding.
EFFECT_STYLES = {'nm': ('#6250d6', 'o', '-'), 'weak': ('#e34948', 's', '--'), 'strong': ('#008300', '^', ':')}


def generate_qbag(config, n, graph, seed):
    """
    Generate a random acyclic QBAG with arguments a0, ..., a{n-1} in topological order: the parents (attackers and
    supporters) of a_i are drawn from a_0, ..., a_{i-1}. The indegree of a_i is drawn uniformly from {0, 1, 2, 3} and
    capped at i. For multitree-like QBAGs, a parent is only added if its ancestors (including itself) are disjoint from
    those of the parents chosen so far, which ensures that there is at most one path between any two arguments;
    if there are not enough such candidates, a_i gets fewer parents.
    The QBAG is determined by (seed, config, n, graph), so it can be regenerated from the results.
    """
    rng = random.Random(f'{seed}-{config}-{n}-{graph}')
    args = [f'a{i}' for i in range(n)]
    ancestors = []  # bitmask of the ancestors of a_i, including a_i
    atts, supps = [], []
    for i in range(n):
        indegree = rng.randint(0, 3)
        candidates = list(range(i))
        rng.shuffle(candidates)
        chosen, covered = [], 0
        for c in candidates:
            if len(chosen) == indegree:
                break
            if config == 'multitree' and ancestors[c] & covered:
                continue
            chosen.append(c)
            covered |= ancestors[c]
        ancestors.append(covered | (1 << i))
        for c in chosen:
            (atts if rng.random() < 0.5 else supps).append((args[c], args[i]))
    initial_strengths = [rng.random() for _ in args]
    return args, initial_strengths, atts, supps


def descendants(args, atts, supps):
    """Return, for every argument index, the boolean mask of the arguments reachable from it."""
    index = {a: i for i, a in enumerate(args)}
    children = [[] for _ in args]
    for s, t in atts + supps:
        children[index[s]].append(index[t])
    masks = [0] * len(args)
    for i in reversed(range(len(args))):  # children have larger indices
        for c in children[i]:
            masks[i] |= masks[c] | (1 << c)
    return [np.array([(m >> j) & 1 for j in range(len(args))], dtype=bool) for m in masks]


def rise_fall_size(curves):
    """For every column of `curves` (grid points x curves), return min(largest rise, largest fall) along the grid."""
    rise = (curves - np.minimum.accumulate(curves, axis=0)).max(axis=0)
    fall = (np.maximum.accumulate(curves, axis=0) - curves).max(axis=0)
    return np.minimum(rise, fall)


def double_flip_size(diffs):
    """
    For every column of `diffs` (grid points x pairs), return the largest d such that the column is >= d, <= -d, >= d
    (or <= -d, >= d, <= -d) at three increasing grid points; this is positive iff the sign flips twice.
    """
    def one_direction(d):
        before = np.vstack([np.full((1, d.shape[1]), -np.inf), np.maximum.accumulate(d, axis=0)[:-1]])
        after = np.vstack([np.maximum.accumulate(d[::-1], axis=0)[::-1][1:], np.full((1, d.shape[1]), -np.inf)])
        return np.minimum(np.minimum(before, -d), after).max(axis=0)
    return np.maximum(one_direction(diffs), one_direction(-diffs))


def analyze(args, initial_strengths, atts, supps, semantics, grid):
    """Sweep the initial strength of every contributor and measure all effects under the given semantics."""
    n = len(args)
    qbaf = QBAFramework(args, initial_strengths, atts, supps, semantics=semantics)
    reach = descendants(args, atts, supps)
    result = {k: 0 for k in ['nm_tested', 'nm_count', 'pairs_tested', 'weak_count', 'strong_count']}
    best = {e: (0.0, '') for e in EFFECTS}
    upper_i, upper_j = np.triu_indices(n, 1)
    for x in range(n):
        if not reach[x].any():
            continue
        strengths = np.empty((len(grid), n))
        for k, s in enumerate(grid):
            qbaf.modify_initial_strength(args[x], float(s))
            final = qbaf.final_strengths
            strengths[k] = [final[a] for a in args]
        qbaf.modify_initial_strength(args[x], initial_strengths[x])

        topics = np.flatnonzero(reach[x])
        sizes = rise_fall_size(strengths[:, topics])
        result['nm_tested'] += len(topics)
        result['nm_count'] += int((sizes > EPS).sum())
        if sizes.max() > best['nm'][0]:
            best['nm'] = (float(sizes.max()), f'{args[x]}->{args[topics[sizes.argmax()]]}')

        # pairs of topics t, t' (both different from x), at least one of which is reachable from x
        keep = (upper_i != x) & (upper_j != x) & (reach[x][upper_i] | reach[x][upper_j])
        ti, tj = upper_i[keep], upper_j[keep]
        if len(ti) == 0:
            continue
        diffs = strengths[:, ti] - strengths[:, tj]
        result['pairs_tested'] += len(ti)
        for effect, sizes in [('weak', rise_fall_size(diffs)), ('strong', double_flip_size(diffs))]:
            result[f'{effect}_count'] += int((sizes > EPS).sum())
            if sizes.max() > best[effect][0]:
                p = sizes.argmax()
                best[effect] = (float(sizes.max()), f'{args[x]}->{args[ti[p]]},{args[tj[p]]}')
    for effect, (size, witness) in best.items():
        result[f'{effect}_max'] = size
        result[f'{effect}_witness'] = witness
    return result


def run_job(job):
    config, n, graph, seed, grid_points = job
    args, initial_strengths, atts, supps = generate_qbag(config, n, graph, seed)
    grid = np.linspace(0, 1, grid_points)
    rows = []
    for name, semantics in SEMANTICS.items():
        start = time.time()
        row = {'config': config, 'n': n, 'graph': graph, 'semantics': name, 'edges': len(atts) + len(supps),
               'attacks': len(atts), 'supports': len(supps), 'mean_indegree': (len(atts) + len(supps)) / n}
        row.update(analyze(args, initial_strengths, atts, supps, semantics, grid))
        row['seconds'] = round(time.time() - start, 3)
        rows.append(row)
    return rows


def run(sizes, graphs_per_size, seed, grid_points, workers, path):
    done = set()
    if os.path.exists(path):
        with open(path) as f:
            for row in csv.DictReader(f):
                done.add((row['config'], int(row['n']), int(row['graph'])))
    jobs = [(c, n, g, seed, grid_points) for n in sorted(sizes, reverse=True) for c in CONFIGS
            for g in range(graphs_per_size) if (c, n, g) not in done]
    print(f'{len(done)} graphs done, {len(jobs)} to go')
    new_file = not os.path.exists(path)
    start = time.time()
    with open(path, 'a', newline='') as f, Pool(workers) as pool:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            writer.writeheader()
        for k, rows in enumerate(pool.imap_unordered(run_job, jobs), 1):
            writer.writerows(rows)
            f.flush()
            if k % 100 == 0 or k == len(jobs):
                print(f'{k}/{len(jobs)} graphs, {time.time() - start:.0f}s', flush=True)


def load(path):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        for key in FIELDS:
            if key in ('config', 'semantics') or key.endswith('witness'):
                continue
            row[key] = float(row[key])
    return rows


def summarize(rows):
    """Aggregate per (config, semantics, n): share of graphs with an effect, share of tested cases, maximal size."""
    groups = {}
    for row in rows:
        groups.setdefault((row['config'], row['semantics'], int(row['n'])), []).append(row)
    summary = []
    for (config, semantics, n), group in sorted(groups.items()):
        entry = {'config': config, 'semantics': semantics, 'n': n, 'graphs': len(group),
                 'mean_indegree': np.mean([r['mean_indegree'] for r in group])}
        for effect, tested in [('nm', 'nm_tested'), ('weak', 'pairs_tested'), ('strong', 'pairs_tested')]:
            entry[f'{effect}_graph_share'] = np.mean([r[f'{effect}_count'] > 0 for r in group])
            total = sum(r[tested] for r in group)
            entry[f'{effect}_case_share'] = sum(r[f'{effect}_count'] for r in group) / total if total else 0.0
            entry[f'{effect}_max'] = max(r[f'{effect}_max'] for r in group)
        summary.append(entry)
    return summary


def series(summary, config, semantics, key):
    entries = [e for e in summary if e['config'] == config and e['semantics'] == semantics]
    return np.array([e['n'] for e in entries]), np.array([e[key] for e in entries])


def style_axis(ax, log):
    """Shared axis styling: recessive grid, few ticks, so that labels can use a large font."""
    ax.grid(color='#e5e5e5', linewidth=0.8)
    ax.spines[['top', 'right']].set_visible(False)
    ax.set_xticks([20, 60, 100])
    if log:
        ax.set_yscale('log')
        ax.yaxis.set_major_locator(matplotlib.ticker.LogLocator(numticks=4))
        ax.yaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    else:
        ax.set_yticks([0, 0.5, 1])


def plot_grid(summary, key, ylabel, path, log=False):
    """One panel per configuration (rows) and effect (columns), one line per semantics."""
    fig, axes = plt.subplots(len(CONFIGS), len(EFFECTS), figsize=(12, 7.5), sharex=True, sharey=True)
    for r, (config, config_label) in enumerate(CONFIGS.items()):
        for c, effect in enumerate(EFFECTS):
            ax = axes[r, c]
            found = False
            for semantics in SEMANTICS:
                x, y = series(summary, config, semantics, f'{effect}_{key}')
                found |= bool((y > 0).any())
                if log:
                    y = np.where(y > 0, y, np.nan)
                ax.plot(x, y, color=COLORS[semantics], marker=MARKERS[semantics], markevery=max(1, len(x) // 6),
                        markersize=9, linewidth=2, label=semantics)
            if not found:
                ax.text(0.5, 0.5, 'No effect\nfound', transform=ax.transAxes, ha='center', va='center',
                        color='#666666')
            style_axis(ax, log)
            if r == 0:
                ax.set_title(EFFECT_SHORT[effect])
            if c == len(EFFECTS) - 1:
                ax.yaxis.set_label_position('right')
                ax.set_ylabel(config_label, rotation=270, labelpad=24)
    fig.supxlabel('Number of arguments')
    fig.supylabel(ylabel)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', ncol=len(SEMANTICS), frameon=False, bbox_to_anchor=(0.5, 1.0),
               handlelength=1.5, columnspacing=1.2)
    fig.tight_layout()
    fig.savefig(path, bbox_inches='tight')
    plt.close(fig)


def plot_per_semantics(summary, path, log=True):
    """One panel per semantics: the largest effect size per number of arguments (over both configurations)."""
    fig, axes = plt.subplots(2, 3, figsize=(12, 7.5), sharex=True, sharey=True)
    panels = axes.flat
    sizes = sorted({e['n'] for e in summary})
    for ax, semantics in zip(panels, SEMANTICS):
        for effect in EFFECTS:
            y = np.array([max(e[f'{effect}_max'] for e in summary if e['semantics'] == semantics and e['n'] == n)
                          for n in sizes])
            color, marker, linestyle = EFFECT_STYLES[effect]
            ax.plot(sizes, np.where(y > 0, y, np.nan) if log else y, color=color, marker=marker, linestyle=linestyle,
                    markevery=max(1, len(sizes) // 6), markersize=9, linewidth=2, label=EFFECT_SHORT[effect])
        style_axis(ax, log)
        ax.set_title(semantics)
    # the sixth panel holds the legend
    legend_ax = axes.flat[len(SEMANTICS)]
    legend_ax.axis('off')
    handles, labels = axes.flat[0].get_legend_handles_labels()
    legend_ax.legend(handles, labels, loc='center', frameon=False, handlelength=2.5)
    axes[0, 2].tick_params(labelbottom=True)  # the panel above the legend needs its own x tick labels
    fig.supxlabel('Number of arguments')
    fig.supylabel('Largest effect size')
    fig.tight_layout()
    fig.savefig(path, bbox_inches='tight')
    plt.close(fig)


def strength_difference_job(job):
    """Mean absolute and mean signed difference between final and initial strengths of all arguments of a QBAG."""
    config, n, graph, seed = job
    args, initial_strengths, atts, supps = generate_qbag(config, n, graph, seed)
    rows = []
    for name, semantics in SEMANTICS.items():
        final = QBAFramework(args, initial_strengths, atts, supps, semantics=semantics).final_strengths
        diffs = np.array([final[a] - tau for a, tau in zip(args, initial_strengths)])
        rows.append({'config': config, 'n': n, 'graph': graph, 'semantics': name,
                     'mean_abs_diff': float(np.abs(diffs).mean()), 'mean_diff': float(diffs.mean())})
    return rows


def strength_differences(rows, seed, workers, path):
    """Regenerate the QBAGs of the results and compute their strength differences (cached in `path`)."""
    if not os.path.exists(path):
        graphs = sorted({(r['config'], int(r['n']), int(r['graph'])) for r in rows})
        with Pool(workers) as pool, open(path, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['config', 'n', 'graph', 'semantics', 'mean_abs_diff', 'mean_diff'])
            writer.writeheader()
            for result in pool.imap_unordered(strength_difference_job, [g + (seed,) for g in graphs], chunksize=20):
                writer.writerows(result)
    with open(path) as f:
        return [{**r, 'n': int(r['n']), 'mean_abs_diff': float(r['mean_abs_diff']), 'mean_diff': float(r['mean_diff'])}
                for r in csv.DictReader(f)]


def plot_strength_differences(differences, path):
    """One panel per configuration: mean |final - initial strength| per number of arguments, one line per semantics."""
    fig, axes = plt.subplots(1, len(CONFIGS), figsize=(12, 5), sharex=True, sharey=True)
    sizes = sorted({d['n'] for d in differences})
    for ax, (config, config_label) in zip(axes, CONFIGS.items()):
        for semantics in SEMANTICS:
            y = [np.mean([d['mean_abs_diff'] for d in differences
                          if d['config'] == config and d['semantics'] == semantics and d['n'] == n]) for n in sizes]
            ax.plot(sizes, y, color=COLORS[semantics], marker=MARKERS[semantics], markevery=max(1, len(sizes) // 6),
                    markersize=9, linewidth=2, label=semantics)
        style_axis(ax, False)
        ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(4))  # the values are far below 1
        ax.autoscale(axis='y')
        ax.set_ylim(bottom=0)
        ax.set_title(config_label)
    fig.supxlabel('Number of arguments')
    fig.supylabel('Mean |final − initial strength|')
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', ncol=len(SEMANTICS), frameon=False, bbox_to_anchor=(0.5, 1.0),
               handlelength=1.5, columnspacing=1.2)
    fig.tight_layout()
    fig.savefig(path, bbox_inches='tight')
    plt.close(fig)


def export_qbags(rows, seed, path):
    """
    Write all QBAGs of the results to the zip archive `path` (a single file qbags.csv; zipped, as the CSV has about
    45 MB), one row per argument: its initial strength and its attackers and supporters (semicolon-separated).
    Initial strengths are written with full precision (repr), so `load_qbags` reproduces the QBAGs exactly.
    """
    graphs = sorted({(r['config'], int(r['n']), int(r['graph'])) for r in rows},
                    key=lambda g: (list(CONFIGS).index(g[0]), g[1], g[2]))
    f = io.StringIO()
    writer = csv.writer(f)
    writer.writerow(['config', 'n', 'graph', 'argument', 'initial_strength', 'attackers', 'supporters'])
    for config, n, graph in graphs:
        args, initial_strengths, atts, supps = generate_qbag(config, n, graph, seed)
        for a, tau in zip(args, initial_strengths):
            writer.writerow([config, n, graph, a, repr(tau),
                             ';'.join(s for s, t in atts if t == a), ';'.join(s for s, t in supps if t == a)])
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as archive:
        archive.writestr('qbags.csv', f.getvalue())


def load_qbags(path):
    """Read the QBAGs written by `export_qbags`: {(config, n, graph): (args, initial_strengths, atts, supps)}."""
    qbags = {}
    with zipfile.ZipFile(path) as archive, archive.open('qbags.csv') as raw:
        for row in csv.DictReader(io.TextIOWrapper(raw, encoding='utf-8', newline='')):
            args, initial_strengths, atts, supps = qbags.setdefault(
                (row['config'], int(row['n']), int(row['graph'])), ([], [], [], []))
            a = row['argument']
            args.append(a)
            initial_strengths.append(float(row['initial_strength']))
            atts.extend((s, a) for s in row['attackers'].split(';') if s)
            supps.extend((s, a) for s in row['supporters'].split(';') if s)
    return qbags


def size_bins(sizes):
    """Bins of ten sizes (5-9, 10-19, ..., 90-100) for the report tables; sizes outside are put into the nearest bin."""
    edges = list(range(10, 100, 10))
    bins = {}
    for n in sizes:
        k = sum(n >= e for e in edges)
        bins.setdefault(k, []).append(n)
    return [(f'{min(ns)}–{max(ns)}', ns) for _, ns in sorted(bins.items())]


def rst_heading(text, char='-'):
    return [text, char * len(text), '']


def rst_link(target):
    return f'`{target} <{target}>`__'


def rst_table(header, rows):
    """Lines of a reStructuredText simple table; the first cell of a row must not be empty."""
    widths = [max(len(row[i]) for row in [header] + rows) for i in range(len(header))]
    rule = '  '.join('=' * w for w in widths)

    def line(row):
        return '  '.join(cell.ljust(w) for cell, w in zip(row, widths)).rstrip()

    return [rule, line(header), rule] + [line(row) for row in rows] + [rule]


def write_report(rows, summary, differences, out):
    sizes = sorted({int(r['n']) for r in rows})
    bins = size_bins(sizes)
    graphs = {c: len({(r['n'], r['graph']) for r in rows if r['config'] == c}) for c in CONFIGS}
    per_size = {c: [e['graphs'] for e in summary if e['config'] == c and e['semantics'] == 'QE'] for c in CONFIGS}
    lines = [*rst_heading('Effects in Random Acyclic QBAGs', '='),
             'Generated by ``random_qbag_effects.py``; see its docstring for the generation procedure and the measures.', '',
             *rst_heading('Setup'),
             f'* Sizes: {min(sizes)} to {max(sizes)} arguments; '
             + ', '.join(f'{CONFIGS[c].lower()}: {graphs[c]} QBAGs ('
                         + (f'{min(per_size[c])}' if min(per_size[c]) == max(per_size[c])
                            else f'{min(per_size[c])}–{max(per_size[c])}') + ' per size)'
                         for c in CONFIGS) + '.',
             '* Indegree of every argument drawn uniformly from {0, 1, 2, 3} (capped by the number of possible parents; '
             'in multitree-like QBAGs, also by the number of parents with disjoint ancestors). Mean indegree: '
             + ', '.join(f'{CONFIGS[c].lower()} {np.mean([r["mean_indegree"] for r in rows if r["config"] == c]):.2f}'
                         for c in CONFIGS) + '.',
             '* Attacks and supports with probability 1/2 each; initial strengths uniform in [0, 1].',
             f'* Every contributor x is swept over a grid of initial strengths; an effect is counted if its size exceeds {EPS:g}.',
             '* Nonmonotonic effects are tested for every contributor x and every topic t reachable from x; pseudo-nonmonotonic '
             'effects for every contributor x and every pair of topics t, t\' of which at least one is reachable from x.',
             '']

    def table(effect, key, fmt):
        table_rows = []
        for semantics in SEMANTICS:
            cells = []
            for _, ns in bins:
                entries = [e for e in summary if e['config'] == config and e['semantics'] == semantics and e['n'] in ns]
                if key == 'graph_share':
                    value = sum(e[f'{effect}_graph_share'] * e['graphs'] for e in entries) / sum(e['graphs'] for e in entries)
                elif key == 'max':
                    value = max(e[f'{effect}_max'] for e in entries)
                cells.append(fmt(value))
            table_rows.append([semantics] + cells)
        return rst_table(['Semantics'] + [label for label, _ in bins], table_rows)

    lines += [*rst_heading('Share of QBAGs With at Least One Effect'),
              'Columns: number of arguments.', '']
    for config, config_label in CONFIGS.items():
        for effect, effect_label in EFFECTS.items():
            lines += [f'**{effect_label} effects, {config_label.lower()} QBAGs**', '']
            lines += table(effect, 'graph_share', lambda v: f'{100 * v:.0f}%') + ['']
    lines += ['Figure: ' + rst_link('occurrence_graphs.pdf'), '',
              *rst_heading('Share of Tested Cases With an Effect'),
              'Share of tested (contributor, topic) pairs (nonmonotonic) and (contributor, topic pair) triples '
              '(pseudo-nonmonotonic) that show the effect.', '',
              'Figure: ' + rst_link('occurrence_cases.pdf'), '',
              *rst_heading('Maximal Effect Size'),
              'Largest effect size found among all QBAGs of the given sizes (0: no effect found).', '']
    for config, config_label in CONFIGS.items():
        for effect, effect_label in EFFECTS.items():
            lines += [f'**{effect_label} effects, {config_label.lower()} QBAGs**', '']
            lines += table(effect, 'max', lambda v: f'{v:.2g}' if v > 0 else '0') + ['']
    lines += ['Figure: ' + rst_link('max_effect_size.pdf'), '',
              'Per semantics, over both configurations (nonmonotonic effects only occur in general acyclic QBAGs):', '',
              'Figure: ' + rst_link('max_effect_size_per_semantics.pdf')
              + ' (linear scale: ' + rst_link('max_effect_size_per_semantics_linear.pdf') + ')', '',
              *rst_heading('Initial vs. Final Strengths'),
              'Mean absolute difference between the final and initial strength of an argument, over all arguments '
              'of a QBAG (including those without attackers and supporters, whose final strength equals their '
              'initial strength), averaged over the QBAGs of each size. Per-QBAG values (also the signed mean '
              'difference) are in ``strength_differences.csv``.', '']
    table_rows = []
    for config, config_label in CONFIGS.items():
        for semantics in SEMANTICS:
            cells = [np.mean([d['mean_abs_diff'] for d in differences
                              if d['config'] == config and d['semantics'] == semantics and d['n'] in ns])
                     for _, ns in bins]
            table_rows.append([config_label, semantics] + [f'{v:.3f}' for v in cells])
    lines += rst_table(['Configuration', 'Semantics'] + [label for label, _ in bins], table_rows)
    lines += ['', 'Figure: ' + rst_link('strength_differences.pdf'), '',
              *rst_heading('QBAGs'),
              'All QBAGs are in ``qbags.zip``, a zipped ``qbags.csv`` with one row per argument (configuration, size, '
              'graph number, argument, initial strength, and the semicolon-separated attackers and supporters of the '
              'argument); ``load_qbags`` reads them back. The file can be regenerated: the QBAGs are generated from the '
              'seed, and ``--report-only`` writes ``qbags.zip`` again if it is missing.', '',
              *rst_heading('Largest Effects Found'),
              'Witness format: contributor->topic (nonmonotonic) or contributor->topic,topic\' (pseudo-nonmonotonic); '
              'the QBAG can be regenerated with ``generate_qbag(config, n, graph, seed)``.', '']
    table_rows = []
    for config, config_label in CONFIGS.items():
        for effect, effect_label in EFFECTS.items():
            for semantics in SEMANTICS:
                candidates = [r for r in rows if r['config'] == config and r['semantics'] == semantics]
                top = max(candidates, key=lambda r: r[f'{effect}_max'])
                if top[f'{effect}_max'] > 0:
                    table_rows.append([config_label, effect_label, semantics, f'{top[f"{effect}_max"]:.3g}',
                                       str(int(top['n'])), str(int(top['graph'])), top[f'{effect}_witness']])
                else:
                    table_rows.append([config_label, effect_label, semantics, '0', '', '', ''])
    lines += rst_table(['Configuration', 'Effect', 'Semantics', 'Size', 'n', 'Graph', 'Witness'], table_rows)
    with open(os.path.join(out, 'README.rst'), 'w') as f:
        f.write('\n'.join(lines) + '\n')


def report(out, seed, workers):
    rows = load(os.path.join(out, 'results.csv'))
    summary = summarize(rows)
    with open(os.path.join(out, 'summary.csv'), 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(summary[0]))
        writer.writeheader()
        writer.writerows(summary)
    plot_grid(summary, 'graph_share', 'Share of QBAGs with an effect', os.path.join(out, 'occurrence_graphs.pdf'))
    plot_grid(summary, 'case_share', 'Share of tested cases with an effect', os.path.join(out, 'occurrence_cases.pdf'),
              log=True)
    plot_grid(summary, 'max', 'Largest effect size', os.path.join(out, 'max_effect_size.pdf'), log=True)
    plot_per_semantics(summary, os.path.join(out, 'max_effect_size_per_semantics.pdf'))
    plot_per_semantics(summary, os.path.join(out, 'max_effect_size_per_semantics_linear.pdf'), log=False)
    if not os.path.exists(os.path.join(out, 'qbags.zip')):
        export_qbags(rows, seed, os.path.join(out, 'qbags.zip'))
    differences = strength_differences(rows, seed, workers, os.path.join(out, 'strength_differences.csv'))
    plot_strength_differences(differences, os.path.join(out, 'strength_differences.pdf'))
    write_report(rows, summary, differences, out)
    print(f'Report written to {os.path.join(out, "README.rst")}')


def parse_sizes(text):
    if ':' in text:
        lo, hi = map(int, text.split(':'))
        return list(range(lo, hi + 1))
    return [int(s) for s in text.split(',')]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--sizes', default='5:100', help='sizes as lo:hi (inclusive) or a comma-separated list')
    parser.add_argument('--graphs-per-size', type=int, default=100)
    parser.add_argument('--grid', type=int, default=101, help='number of initial strengths per contributor sweep')
    parser.add_argument('--seed', type=int, default=0)
    parser.add_argument('--workers', type=int, default=os.cpu_count())
    parser.add_argument('--out', default='random_qbag_results')
    parser.add_argument('--report-only', action='store_true')
    options = parser.parse_args()
    os.makedirs(options.out, exist_ok=True)
    if not options.report_only:
        run(parse_sizes(options.sizes), options.graphs_per_size, options.seed, options.grid, options.workers,
            os.path.join(options.out, 'results.csv'))
    report(options.out, options.seed, options.workers)
