#!/usr/bin/env python3
"""Turn Kɪɴɢ's own material file (我自己做的素材.txt format) into the
<script type="text/plain" id="sozai"> block inside index.html.

Usage:  python3 tools/sozai.py path/to/素材.txt

File format it reads:
  ===== 颜文字（顔文字）… =====      single-line kaomoji, one per line
  ===== 短装饰 / 长装饰 … =====       single-line decorations
  ===== 多行 / 文字模板 … =====       multi-line items, separated by ✂ lines
"t e x t" / "text" placeholders become {} so the site's 装饰字 box fills them in.
Every item gets one of the site's existing themes by simple character rules.
"""
import re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
HTML = ROOT / 'index.html'


def has(s, chars):
    return any(c in s for c in chars)


FEST = ['🎄', '🎅', '🎁', '🦌', '🛷', '⛄', '☃', '🔔', '🕯', '🎂', '🎉', '🎊', '🎈', '🥂', '🧦', '🧣', '🎃', '👻', '🦇', '🕸', '🕷',
        'Merry', 'Christmas', 'X\'mas', 'Birthday', 'ᴍᴇʀʀʏ', 'ᴹᵉʳʳʸ', 'ᴹ ᵉ ʳ ʳ ʸ', 'おたんじょうび', '𝕄𝕖𝕣𝕣𝕪', '𝑀𝑒𝑟𝑟𝑦', '𝑴𝒆𝒓𝒓𝒚',
        '𝓜𝓮𝓻𝓻𝔂', '𝙼𝚎𝚛𝚛𝚢', '𝘔𝘦𝘳𝘳𝘺', '𝙈𝙚𝙧𝙧𝙮', 'ℳℯ𝓇𝓇𝓎', '𝑯𝒂𝒑𝒑𝒚 𝑩𝒊𝒓𝒕𝒉𝒅𝒂𝒚', '𝐻𝑎𝑝𝑝𝑦', '当', '選', '🎀　ᴍᴇʀʀʏ']
FOOD = ['🍓', '🍒', '🍰', '🧁', '🍮', '🍪', '🍩', '🍨', '🍧', '🍡', '🍜', '🍔', '🍟', '🍗', '🥐', '🥞', '🧋', '☕', '🍵', '🥛', '🍼',
        '🍫', '🍭', '🍬', '🍯', '🍙', '🥨', '🍞', '🥪', '🍳', '🍑', '🍋', '🍉', '🍇', '🍎', '🍊', '🥧', '🍠', '🍲', '🥄', '🍴', '🥢',
        '🫖', '🧃', '🍷', '🍹', '🍦', '🧇', '🍊', 'ڡ', 'ﾓｸﾞ', 'おいし', '旦']
SLEEP = ['ᶻ', '𝗓', 'zzz', 'zZ', 'Zz', '💤', 'ｽﾔｧ', 'ｵﾔｽﾐ', 'おやすみ', 'ﾈﾑｲ', '🛏', '🥱', '｡o○', '.｡o']
SAD = ['╥', 'т', '߹', 'ᵕ̩̩', '•̥', 'ㅠ', 'ㅜ', 'ಥ', '꒦', '💧', ';ω;', '；ω；', 'ᵒ̴̶̷̥́', '˃̣̣̥', '‸', 'T_T', 'T▽T', 'இ', '°̥̥̥', '；Д；',
       '; ;', ' ; ', '(ᐡ ;', '•̥̥̥', 'ᵕ̣̣̣', 'ノД`', '´-﹏-`', '﹏<', '︿', '◞‸◟', 'ऽ', '；∀；', 'ﾟ´ω`ﾟ', 'ﾟ´-`ﾟ', 'ﾟ´⩊`ﾟ', 'ᵒ̴̶̷̤-ᵒ̴̶̷̤',
       'o̴̶̷̥', 'ᵒ̴̶̷᷄﹏', '⌑', '>﹏<', 'ﾉ_<', 'ᵒ̶̶̷̥́']
ANGRY = ['💢', 'ꐦ', '╬', 'ﾑｯ', 'ﾌﾝ', 'ぷん', 'ぷぅ', '`^´', '`н´', 'Д´', 'ò', '`꒳´', '`ω´', '`ᵕ´', '` ᴖ ´', 'ｰ̀', 'ε´', '•̀ε•́', '`ㅂ´',
         '`^´', '눈', '言', '`д´', '⤚ ¬', 'ᓀ ꒳ ᓂ', 'ᓀ ᵕ ᓂ', '•̀ ₃ •́', '` ₃ ´', '•ૅㅁ•', '´ε｀', '`ε´', '¬ ₃ ¬', '˘• ₃ •˘', 'ꐦ ̫']
SHOCK = ['⊙', '°ㅁ°', '° ̫ °', '!?', '！？', '‼', 'Σ', 'Ꙩ', '꒪', '⌓', 'ᵎᵎ', '!!', 'ﾟДﾟ', 'ﾟдﾟ', '°Д°', '° ﻌ °', '° ᵕ °', '◉', '°ᗜ°', 'ㅇㅁㅇ',
         '!?', '?!', 'Ꙭ', '꒪ ̫ ꒪', '° ꒳ °', '°⌓°', '⊖', 'ㅇㅂㅇ', '?']
MEH = ['¬', '…', '･･･', 'ㅡ', 'ಠ', '¯', '˙-˙', '-_-', 'ー_ー', '_ゝ', '◔_◔', 'ㅅ_ㅅ', 'ㅎ_ㅎ', 'ㅇㅅㅇ;', 'ε｀', '´-ι_-', '≖', '¯꒳¯', '- -']
HELLO = ['ﾉｼ', 'ヾ', 'ﾉﾞ', '👋', 'ｵﾊﾖ', 'ﾊﾞｲ', 'またね', 'おはよう', 'ohayo', 'Ohayo', '𝑶𝒉𝒂𝒚𝒐', 'ᵒᑋᵃᵞᵒ', '𝐺𝒐𝒐𝒅', 'ﾔｯﾎｰ', 'ﾁﾗｯ', '|ω･',
         '☀️ ⋆｡˚ おはよう', 'ﾉ ﾞ', ')ﾉ', ')ﾉ', ')ﾉ', 'ﾉ♡', 'ﾉ⌒', 'ﾉ ⌒']
CHEER = ['و', 'ง', 'ᕙ', '✊', 'ﾌｧｲﾄ', 'ゞ', 'ゝ', '٩', '۶', '🔥', 'ﾔｯﾀｰ', 'ｼｬｷｰﾝ', 'ｷﾗｰﾝ', 'ᶠⁱᵍʰᵗ', '⚡', 'b｡', ')b']
MUSIC = ['♪', '♫', '♬', '♩', '🎧', '🎤', '𝄞', '🎶', '💿', '🎹', '🎸', '🥁', '🎼', '📻', '🎙']
SHY = ['⸝⸝', '//', '⁄', '〃', 'きゅん', 'ﾃﾚ', 'ﾄﾞｷｯ', '/ ̫ /', '*ﾉωﾉ', '/ω＼', '>﹏<⸝']
HEART = ['♡', '♥', '💗', '💖', '💘', '💕', 'ᰔ', 'ෆ', 'ღ', '❤', '🩷', '💌', '💋', 'ᶫᵒᵛᵉ', 'love', 'Love', 'ﾁｭ', 'ᶜʰᵘ', '𝑐ℎ𝑢', '🫶', '💝',
         '❥', '𝑙𝑜𝑣𝑒', '💞', '😘', 'ʚ♥ɞ', '³', 'ε˘', '💍']
ANIMAL = ['ʕ', 'ᴥ', 'ﻌ', 'ฅ', '₍^', '^₎', '/ᐠ', 'ᐟ\\', 'U・', '∪', '🐰', '🐻', '🐱', '🐶', '🐑', '🐧', '🦊', 'ᕱ⑅ᕱ', '₍ᐢ', '꒰ᐢ', '꒰ ᐢ',
          '(ᐢ', '( ᐢ', '૮', 'ᐡ', '/)/)', '(\\_/)', '=^', 'ΦωΦ', '(U ', '( U', 'Ｕ', '🐾', '🐇', '🐩', '🐈', 'ψ₍^', '🦢', '🪿', '🦌', 'ﾜﾝ', 'ﾆｬ', '/) /)',
          '∩ ∩', '◜◝◜◝']
ACTION = ['つ', '⊂', '⊃', 'っ', '੭', 'づ', '人', '⊂二', '┏', '┛', '└', '┐', 'ε=', '≡', '-=≡', '彡', '꜆꜄', 'ゞ', 'ପ', 'ଓ', '⸜', '⸝']
SKY = ['✦', '✧', '⋆', '☆', '★', '⟡', '𖤐', '✩', '✮', '⭐', '🌟', '✨', '💫', '☾', '☽', '🌙', '🪐', '✰', '✫', '✶', '✵', '⭒', '⭑', '彡']
FLOWER = ['✿', '❀', 'ꕤ', '✾', '❁', '⚘', '🌸', '🌷', '🌼', '💐', '🦋', '🌹', 'ꕥ', '❦', '𖧷', '🌱', '🍀', '🍃', '🍂', '🍁', '𑁍', '✽']
WEATHER = ['☁', '☂', '☀', '☼', '❄', '❅', '❆', '🌨', '🌈', '🌊', '⛅', '🌧', '☃', '⛄', '🫧', '🌤', '❅']
LINE = ['─', '━', '┈', '┄', '╌', '︶', '︵', '⌒', '﹏', '～', '〰', '⋯', '∿', '‿', '⏜', '･ﾟ･｡', '⋱⋰', '· · ·', '- - -', '・・・', '〰︎', '══']
CUTE_FACE = ['ᐢ', 'ᵕ', '꒳', 'ᴗ', '̫', 'ω', '∧＿∧', '∧  ∧', '^ω^', '･ω･', 'ﾟ∀ﾟ', '´∀', '˘', '•', '◕', 'ᗜ']


def tag_kao(s):
    for tag, keys in (('节日', FEST), ('晚安', SLEEP), ('吃东西', FOOD), ('哭哭', SAD), ('生气', ANGRY), ('音乐', MUSIC),
                      ('惊讶', SHOCK), ('打招呼', HELLO), ('加油', CHEER), ('害羞', SHY), ('爱心', HEART), ('无语', MEH),
                      ('小动物', ANIMAL), ('动作', ACTION)):
        if has(s, keys):
            return tag
    return '开心'


def tag_short(s):
    for tag, keys in (('节日', FEST), ('音乐', MUSIC), ('吃东西', FOOD), ('花花', FLOWER), ('爱心', HEART),
                      ('天气', WEATHER), ('星星', SKY)):
        if has(s, keys):
            return tag
    return '小物件'


def tag_long(s):
    for tag, keys in (('节日', FEST), ('分割线', LINE), ('音乐', MUSIC), ('吃东西', FOOD), ('爱心', HEART),
                      ('花花', FLOWER), ('天气', WEATHER)):
        if has(s, keys):
            return tag
    return '星空'


LOVEW = ['Love', 'love', 'LOVE', '𝓛𝓸𝓿𝓮', '𝑳𝒐𝒗𝒆', '𝕃𝕠𝕧𝕖', '𝙻𝚘𝚟𝚎', '𝘓𝘰𝘷𝘦', 'ᴸᵒᵛᵉ', 'You', '𝒀𝒐𝒖', '𝘜 ＆ 𝘔𝘌', '𝒻ℴ𝓇 𝓎ℴ𝓊',
         'ᴹʸ ᶠᵃᵛᵒʳⁱᵗᵉ', '𝑴𝒚 𝒂𝒏𝒈𝒆𝒍', '𝓕𝓸𝓻 𝔂𝓸𝓾', '𝑭𝒐𝒓 𝒚𝒐𝒖', '𝒀𝒐𝒖 𝒂𝒓𝒆', '𝓛𝓸𝓿𝓮 𝔂𝓸𝓾']


def tag_art(s):
    if has(s, FEST):
        return '节日'
    if sum(s.count(c) for c in ('🍓', '🍒')) >= 2:
        return '吃东西'
    if has(s, LOVEW):
        return '爱心'
    if has(s, ANIMAL) or has(s, ['∧＿∧', '∧  ∧', '^ω^', '･ω･', 'ﾟ∀ﾟ', '◜◝', '( .', '(  .', '(  ›', 'ᗜ', '꒳']):
        return '小动物'
    if has(s, HEART) or has(s, ['𝓛𝓸𝓿𝓮', '𝑳𝒐𝒗𝒆', '𝕃𝕠𝕧𝕖', '𝙻𝚘𝚟𝚎', '𝘓𝘰𝘷𝘦', 'ᴸᵒᵛᵉ', '𝒀𝒐𝒖']):
        return '爱心'
    if has(s, SKY + ['⊹', '˚']):
        return '星空'
    return '日常'


def tag_txt(s):
    if has(s, FEST):
        return '节日'
    return '卡片' if '\n' in s else '装饰字'


def parse(path):
    src = pathlib.Path(path).read_text(encoding='utf-8').lstrip('﻿')
    out, t, multi, buf = [], None, False, []

    def push(v):
        if v:
            out.append((t, v))

    def flush():
        nonlocal buf
        if multi:
            while buf and not buf[0].strip():
                buf.pop(0)
            while buf and not buf[-1].strip():
                buf.pop()
            if buf:
                push('\n'.join(buf))
        buf = []

    for line in src.split('\n')[2:]:
        line = line.rstrip(' \t\r')
        h = re.match(r'^\s*={3,}\s*(.*?)\s*={3,}\s*$', line)
        if h:
            flush()
            n = h.group(1)
            t = ('art' if re.search('多行|複数行', n) else 'txt' if re.search('文字模板|文字入れ', n) else
                 'long' if re.search('长装饰|長い装飾', n) else 'short' if re.search('短装饰|短い装飾', n) else 'kao')
            multi = t in ('art', 'txt')
            continue
        if not t:
            continue
        if re.match(r'^\s*✂', line):
            if multi:
                flush()
            continue
        if multi:
            buf.append(line)
        elif line.strip():
            push(line.strip())
    flush()
    return out


def clean(t, s):
    s = s.replace('\\\\', '\\')
    if '\n' in s and s.startswith('"') and s.endswith('"'):
        s = s[1:-1]
    s = s.replace('​', '').replace('‪', '').replace('‬', '')
    s = re.sub(r't e x t', '{}', s)
    s = re.sub(r'(?<![A-Za-z])text(?![A-Za-z])', '{}', s)
    if '{}' in s:
        t = 'txt'
    s = '\n'.join(l.rstrip(' \t') for l in s.split('\n'))
    return t, s


def existing_strings(html):
    m = re.search(r'<script type="text/plain" id="data">\n(.*?)</script>', html, re.S)
    seen, multi, buf = set(), False, []
    for line in m.group(1).split('\n'):
        line = line.rstrip(' \t\r')
        if line.startswith('@'):
            if multi and buf:
                seen.add('\n'.join(buf).strip('\n'))
            buf = []
            multi = line.split(' ')[0][1:] in ('art', 'txt2')
            continue
        if multi:
            if line == '~~':
                seen.add('\n'.join(buf).strip('\n'))
                buf = []
            else:
                buf.append(line)
        elif line.strip():
            seen.add(line.strip())
    return seen


TAGGERS = {'kao': tag_kao, 'short': tag_short, 'long': tag_long, 'art': tag_art, 'txt': tag_txt}
ORDER = {
    'kao': ['开心', '爱心', '害羞', '哭哭', '生气', '惊讶', '无语', '打招呼', '晚安', '小动物', '吃东西', '加油', '音乐', '动作', '节日'],
    'short': ['星星', '爱心', '花花', '天气', '音乐', '吃东西', '小物件', '节日'],
    'long': ['分割线', '星空', '爱心', '花花', '天气', '音乐', '吃东西', '节日'],
    'art': ['小动物', '爱心', '星空', '吃东西', '日常', '节日'],
    'txt': ['装饰字', '卡片', '节日'],
}


def build(path):
    html = HTML.read_text(encoding='utf-8')
    seen = existing_strings(html)
    groups, stats = {}, {'in': 0, 'dup': 0, 'site': 0}
    for t, s in parse(path):
        stats['in'] += 1
        t, s = clean(t, s)
        if s in seen:
            stats['dup' if s not in existing_strings.cache else 'site'] += 1
            continue
        seen.add(s)
        g = TAGGERS[t](s)
        groups.setdefault((t, g), []).append(s)
    lines = []
    for t in ('kao', 'short', 'long', 'art', 'txt'):
        for g in ORDER[t]:
            items = groups.pop((t, g), [])
            if not items:
                continue
            ml = [s for s in items if '\n' in s]
            sl = [s for s in items if '\n' not in s]
            if sl:
                lines.append(f'@{t} {g}')
                lines.extend(sl)
            if ml:
                lines.append(f'@{"txt2" if t == "txt" else t} {g}')
                lines.append('\n~~\n'.join(ml))
    assert not groups, groups.keys()
    for l in lines:
        for row in l.split('\n'):
            assert not (row.startswith('@') and row not in lines), row
            assert '</script' not in row.lower()
    block = '<script type="text/plain" id="sozai">\n' + '\n'.join(lines) + '\n</script>'
    if 'id="sozai"' in html:
        html = re.sub(r'<script type="text/plain" id="sozai">\n.*?</script>', lambda _: block, html, flags=re.S)
    else:
        html = html.replace('</script>\n\n<script>\n{', '</script>\n' + block + '\n\n<script>\n{', 1)
    HTML.write_text(html, encoding='utf-8')
    return stats, lines


existing_strings.cache = set()

if __name__ == '__main__':
    html0 = HTML.read_text(encoding='utf-8')
    existing_strings.cache = existing_strings(html0)
    stats, lines = build(sys.argv[1])
    heads = [l for l in lines if l.startswith('@')]
    n = sum(1 for l in lines if not l.startswith('@'))
    print(stats)
    print('sections:', len(heads))
