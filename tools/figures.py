"""Rebuild all charts from the published summaries. Python 3.9+, standard library."""
import csv
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    with (ROOT / 'data' / (name + '.csv')).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def chart(name, title, subtitle, rows, labels):
    colors = ['#93b7f6', '#51e5bb', '#ffbf70']
    height = 145 + 110 * len(rows)
    svg = ET.Element('svg', xmlns='http://www.w3.org/2000/svg',
                     viewBox=f'0 0 900 {height}', width='900', height=str(height))
    ET.SubElement(svg, 'rect', width='900', height=str(height), fill='#101b2b', rx='14')

    def text(x, y, value, color='#f5f8ff', size=17):
        ET.SubElement(svg, 'text', x=str(x), y=str(y), fill=color,
                      style=f'font: {size}px sans-serif').text = value

    text(32, 42, title, size=27)
    text(32, 73, subtitle, '#b8c8dc')
    for j, label in enumerate(labels):
        text(32 + j * 280, 109, label, colors[j])
    scale = 555 / max(max(values) for _, values in rows)
    for i, (label, values) in enumerate(rows):
        y = 134 + 110 * i
        text(32, y + 18, label)
        delta = 100 * (values[1] / values[0] - 1)
        text(32, y + 46, f'{delta:+.1f}%', colors[1] if delta >= 0 else colors[2], 21)
        print(name, label, f'{delta:+.1f}%')
        for j, value in enumerate(values):
            w = value * scale
            ET.SubElement(svg, 'rect', x='205', y=str(y + j * 28),
                          width=f'{w:.2f}', height='19', rx='3', fill=colors[j])
            text(218 + w, y + j * 28 + 16, f'{value:.1f}', colors[j])
    ET.indent(svg)
    path = ROOT / 'figures' / (name + '.svg')
    path.write_text(ET.tostring(svg, encoding='unicode') + '\n', encoding='utf-8')


game = read('cyberpunk')
pairs = []
output = []
for date in sorted({r['date'] for r in game}):
    single, dual = sorted((r for r in game if r['date'] == date), key=lambda r: r['gpus'])
    assert (single['gpus'], dual['gpus'], single['queue']) == ('1', '2', 'shared')
    pairs.append((date, [float(r['game_avg_fps']) for r in (single, dual)]))
    output.append((date, [float(r['layer_total_fps']) for r in (single, dual)]))
chart('output', 'Cyberpunk 2077   /   Total FPS including generated frames',
      'Measured by the layer   ·   4K HDR10   ·   RT on   ·   LSFG 4.0 at 3×',
      output, ['Single GPU, shared', 'NVLink, shared then dedicated'])
chart('cyberpunk', 'Cyberpunk 2077   /   Rendered FPS',
      '4K HDR10   ·   RT on   ·   LSFG 4.0 at 3×   ·   One run per bar',
      pairs, ['Single GPU, shared', 'NVLink, shared then dedicated'])
chart('synthetic', 'Synthetic copy load   /   Rendered FPS',
      'LSFG 4.0 at 3×   ·   Median of three runs   ·   Change vs single GPU for dedicated NVLink',
      [(r['copy_load'].title(), [float(r[k]) for k in
        ('single_shared', 'dual_dedicated', 'dual_shared')])
       for r in read('synthetic') if r['model'] == '4.0'],
      ['Single GPU, shared', 'NVLink, dedicated', 'NVLink, shared'])
