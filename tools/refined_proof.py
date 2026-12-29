#!/usr/bin/env python3
import datetime, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from author_em_proof import MemoryProof
from check_variable import cut
from family_proof import LOW, UP, page
from refined_release import baseline, config

CFG = config()
matplotlib.rcParams['svg.hashsalt'] = 'VeryPeriSerifRefined' + CFG['version']
INK, OLD = '#272333', '#8b8580'
WORDS = {'Regular': ('мелочь, число', 'молчал, лечим', 'мысль, поляна', 'мәлімет, әлем', 'ілмек, болмыс'),
         'Italic': ('город, ғылым', 'үміт, ұлт, күн', 'Қуаныш, Ңың', 'Щука, Цвет', 'Җиңү, Ҳуқуқ')}
LETTERS = ('ӁӃӅӇӋӒӚӪӬӶӸԒԚԜѢѲѴ', 'ӂӄӆӈӌӓӛӫӭӷӹԓԛԝѣѳѵ', 'ҐЄІЇЂЃЅЈЉЊЋЌЎЏҔҖҘҜҠҤ', 'ҫҳҷҹӏӑӕӗӣӯӳӵӝӟӥӧӱәғқң')
SAMPLES = (('Їжак, ґанок, мрія', 'uk'), ('Ўсё добра, воўк', 'be'), ('Љубав, њива, ђак', 'sr'), ('Ѓорѓи ќе дојде', 'mk'),
           ('Җиңү көне, һава', 'tt'), ('Ҡурай ҙур, ҫәскә', 'ba'), ('Ҷаҳон, қонун, ӯро', 'tg'), ('хлѣбъ, ѳита, мѵро', 'ru'))
SIGNS = (('Н⁰¹²³⁴⁵⁶⁷⁸⁹ Н₀₁₂₃₄₅₆₇₈₉', {}), ('½ ¼ ¾ ⅓ ⅔  13/25  7/16', {'frac': True}), ('π Δ Ω √ ∑ ∏ ∫ ∂ ± ≠ ≤ ≥ ∞ ‴', {}),
         ('← → ↑ ↓ ↔ ↕ ↖ ↗ ↘ ↙ † ‡', {}), ('1500₽ 900₴ 700₸ Ə ə', {}), ('«А-Б» (Н) ¿Ю? [Е]', {'case': True}))


def comparison(style, old, new):
    fig, ax = page(f'{style} · {CFG["baseline_version"]} / {CFG["version"]}', 1700, 1040)
    for x, proof, color, version in ((60, old, OLD, CFG['baseline_version']), (890, new, INK, CFG['version'])):
        ax.text(x, 100, version, fontsize=15, color='#69656a')
        for i, word in enumerate(WORDS[style]):
            assert proof.line(ax, word, x, 235 + i * 180, 128, color=color) < x + 800, word
    return fig


def alphabet(style, new):
    fig, ax = page(f'{style} · {CFG["version"]}', 1700, 1040)
    for i, text in enumerate((UP[:21], UP[21:], LOW[:21], LOW[21:])):
        assert new.line(ax, text, 60, 190 + i * 130, 105, color=INK) < 1690
    if style == 'Regular':
        new.line(ax, 'НЕ ТЕ ТТ ОО АЛ КА АМ', 60, 760, 120, features={'dlig': True}, color=INK)
        new.line(ax, 'прямые формы цвет линия', 60, 930, 120, features={'ss11': True}, color=INK)
    else:
        new.line(ax, 'НЕ ТЕ ТТ ОО АЛ КА АМ', 60, 760, 120, features={'dlig': True}, color=INK)
        new.line(ax, 'Съешь ещё этих булок', 60, 930, 120, color=INK)
    return fig


def letters(style, new):
    fig, ax = page(f'{style} · {CFG["version"]}', 1700, 1180)
    for i, text in enumerate(LETTERS):
        assert new.line(ax, text, 60, 180 + i * 130, 105, color=INK) < 1690, text
    for i, (text, language) in enumerate(SAMPLES):
        assert new.line(ax, text, 60 + i % 2 * 820, 720 + i // 2 * 130, 96, color=INK, language=language) < 860 + i % 2 * 830, text
    return fig


def signs(style, new):
    fig, ax = page(f'{style} · {CFG["version"]}', 1700, 1040)
    for i, (text, features) in enumerate(SIGNS):
        assert new.line(ax, text, 60, 190 + i * 150, 110, features=features, color=INK) < 1690, text
    return fig


def sizes(style):
    spots = CFG['variable']['axis']
    fig, ax = page(f'{style} · {CFG["version"]} · opsz {spots["minimum"]} / {spots["maximum"]}', 1700, 1180)
    for i, spot in enumerate((spots['minimum'], spots['maximum'])):
        proof = MemoryProof(cut(f'build/release/VeryPeriSerifVF-{style}.ttf', spot, True)[1])
        ax.text(60, 110 + i * 560, str(spot), fontsize=15, color='#69656a')
        assert proof.line(ax, 'Қазақ Книга', 60, 370 + i * 560, 300, color=INK) < 1690
        assert proof.line(ax, 'Жүрегім менің', 60, 570 + i * 560, 170, color=INK) < 1690
    return fig


def main():
    images = Path('docs/img')
    target = Path(f'docs/specimen/VeryPeriSerif-Refined-{CFG["version"]}.pdf')
    date = datetime.datetime.fromisoformat(CFG['date']).replace(tzinfo=datetime.timezone.utc)
    with PdfPages(target, metadata={'Title': f'Very Peri Serif {CFG["version"]}', 'CreationDate': date, 'ModDate': date}) as pdf:
        for style in ('Regular', 'Italic'):
            old = MemoryProof(baseline(style))
            new = MemoryProof(Path(f'build/release/VeryPeriSerif-{style}.ttf').read_bytes())
            changed = CFG['changed_glyphs'][style]
            sheets = [('comparison', comparison(style, old, new))] if changed else []
            sheets.append(('alphabet', alphabet(style, new)))
            if CFG['new_characters'] or changed:
                sheets.append(('letters', letters(style, new)))
            if CFG['new_characters']:
                sheets.append(('signs', signs(style, new)))
            sheets.append(('sizes', sizes(style)))
            for name, fig in sheets:
                fig.savefig(images / f'refined-{CFG["version"]}-{style.lower()}-{name}.png', dpi=150, metadata={'Software': None})
                pdf.savefig(fig)
                plt.close(fig)
    print(target)


if __name__ == '__main__':
    main()
