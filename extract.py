"""Build the base-game research index from the local installation."""
import json
import re
from graphlib import TopologicalSorter
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parent / 'Alpha Centauri'

# Editorial research tracks, not claims about scientific maturity.
TRACKS = {
    'Energy and materials': 'Super Fusion Alloys Chemist Surface Metal Solids Fossil SupLube',
    'Computing and industry': 'Indust InfNet Poly Algor PlaNets NanoMin IndAuto OptComp IndRob',
    'Life and cognition': 'Biogen MindMac Brain Gene BioEng BioMac Neural Viral',
    'Physical science and space': 'Physic Chaos E=Mc2 Subat String Unified Gravity Magnets Space Orbital',
    'Society and institutions': 'Psych Mobile MilAlg DocInit DocFlex Integ DocAir DocLoy EthCalc IndEcon Cyber Eudaim WillPow',
    'Environment and economics': 'Ecology EnvEcon EcoEng PlaEcon EcoEng2 SentEco',
    'Speculative capabilities': 'MatComp AGrav Quantum SingMec ConSing TempMec ProbMec DigSent HAL9000 DocSec Matter HomoSup QuanMac NanEdit',
    'Planet and transcendence': 'CentMed Thresh CentEmp CentPsi AlphCen Create CentGen TranT',
}


def read(name):
    return (GAME / name).read_text(encoding='cp1252')


def extract():
    tracks = {}
    for track, codes in TRACKS.items():
        for code in codes.split():
            if code in tracks:
                raise ValueError(f'Duplicate classification: {code}')
            tracks[code] = track

    shorts = {}
    for slot, text in re.findall(r'^#TECH(\d+)\n([^\n]+)', read('TECHSHORTS.txt'), re.M):
        if int(slot) in shorts:
            raise ValueError(f'Duplicate description: {slot}')
        shorts[int(slot)] = text.strip().lstrip('^').strip('"')

    section = read('alpha.txt').split('\n#TECHNOLOGY\n', 1)[1].split('\n\n', 1)[0]
    nodes = {}
    # Disabled rows still consume a TECH number, including the expansion slots.
    for slot, row in enumerate(section.splitlines()):
        name, code, power, tech, wealth, growth, a, b, flags = map(str.strip, row.split(','))
        if 'Disable' in (a, b):
            continue
        if code in nodes or not shorts.get(slot):
            raise ValueError(f'Duplicate ID or missing description: {code} (TECH{slot})')
        nodes[code] = dict(slot=slot, name=name, description=shorts[slot],
                           requires=[p for p in (a, b) if p != 'None'], leads_to=[],
                           weights=dict(power=int(power), tech=int(tech), wealth=int(wealth), growth=int(growth)),
                           flags=flags, track=tracks.pop(code))
    if tracks:
        raise ValueError(f'Classified IDs absent from game: {list(tracks)}')
    for code, node in nodes.items():
        for parent in node['requires']:
            if parent not in nodes:
                raise ValueError(f'{code} requires unknown technology {parent}')
            nodes[parent]['leads_to'].append(code)
    graph = {code: node['requires'] for code, node in nodes.items()}
    for code in TopologicalSorter(graph).static_order():
        nodes[code]['tier'] = 1 + max((nodes[p]['tier'] for p in graph[code]), default=0)
    return nodes


def main():
    nodes = extract()
    edges = sum(len(n['requires']) for n in nodes.values())
    roots = sum(not n['requires'] for n in nodes.values())
    summary = f'{len(nodes)} technologies, {edges} prerequisite links, {roots} starting technologies.'
    lines = ['# SMAC research index', '', summary, '',
             'Tracks are provisional. Tier counts the longest prerequisite path, starting at 1.', '']
    for track in TRACKS:
        lines.extend([f'## {track}', '', '| Tier | Technology | Requires | Game description |',
                      '| ---: | --- | --- | --- |'])
        for node in sorted(nodes.values(), key=lambda n: (n['tier'], n['name'])):
            if node['track'] == track:
                parents = ' + '.join(nodes[p]['name'] for p in node['requires']) or '—'
                lines.append(f"| {node['tier']} | {node['name']} | {parents} | {node['description']} |")
        lines.append('')
    (HERE / 'smac.json').write_text(json.dumps(nodes, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    (HERE / 'index.md').write_text('\n'.join(lines), encoding='utf-8')
    print(summary)


if __name__ == '__main__':
    main()
