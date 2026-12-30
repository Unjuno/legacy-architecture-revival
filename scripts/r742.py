"""Freeze two candidate counts from old profiles before fresh timing."""
from r741 import run, CAP, MENU, ARMS, json, sys, Path, save


def select():
    report = json.loads(Path('results/r741/report.json').read_text())
    original = json.loads(Path('results/r741/selection.json').read_text())
    choices = []
    for i,profile in enumerate(report['profiles']):
        training = json.loads(Path(f'results/r737/{73701+i}.json').read_text())['training']['ns']
        row = {}
        for j,arm in enumerate(ARMS[:2]):
            cost = training if j else 0
            smaller = max((n for n in MENU if
                           profile[f'{arm}_{n}']['ns'][1]*1000+cost<=800*CAP),default=0)
            larger = original[str(74101+i)]['1000'][j]
            row[arm] = [smaller,larger]
        choices.append(row)
    return choices


if __name__=='__main__':
    root = Path(sys.argv[1])
    choices = select()
    save(root/'selection.json',choices)
    for seed in range(74301,74351):
        i = (seed-74301)%5
        jobs = [(arm,n) for arm,counts in choices[i].items() for n in sorted(set(counts)) if n]
        save(root/f'{seed}.json',run(seed,73701+i,jobs))
