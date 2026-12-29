"""Add furigana markup (｜漢字《よみ》) to child-facing Japanese text.
Usage: from furigana import ann, ann_week
Text inside 【…】 (the word a question asks about), {} blanks and existing ｜…《…》 is left untouched.
FIX holds corrections for readings the dictionary gets wrong; add to it whenever a review finds one."""
import re, pykakasi
_k = pykakasi.kakasi()
KJ = r'[一-龥々]'
FIX = {
 '｜画《が》｜目《め》': '｜画目《かくめ》', '｜日本《にっぽん》': '｜日本《にほん》', '｜牛《うし》にゅう': '｜牛《ぎゅう》にゅう',
 '｜帯《おび》｜分数《ぶんすう》': '｜帯分数《たいぶんすう》', '｜仮《かり》｜分数《ぶんすう》': '｜仮分数《かぶんすう》',
 '｜小《ちー》さ': '｜小《ちい》さ', '｜組《く》に': '｜組《くみ》に', 'にごる｜音《おと》': 'にごる｜音《おん》',
 'け｜算《さん》': 'け｜算《ざん》', 'り｜算《さん》': 'り｜算《ざん》', 'し｜算《さん》': 'し｜算《ざん》', 'き｜算《さん》': 'き｜算《ざん》',
 'には｜入《い》りません': 'には｜入《はい》りません',
 'の｜内《ない》がわ': 'の｜内《うち》がわ', '｜対《つい》': '｜対《たい》', 'の｜間《ま》に': 'の｜間《あいだ》に',
 '｜位《くらい》になった': '｜位《い》になった', '｜歳《とし》': '｜歳《さい》', '｜止《や》める': '｜止《と》める',
 '｜入《いっ》': '｜入《はい》', '｜入《い》ろう': '｜入《はい》ろう', 'が｜入《い》る': 'が｜入《はい》る',
 '2｜回《まわ》つ': '2｜回《かい》つ', 'その｜日《にち》': 'その｜日《ひ》', '10｜本《ほん》の｜指': '｜10本《じっぽん》の｜指',
 '｜目《め》ひょう': '｜目《もく》ひょう',
 '｜表《おもて》に': '｜表《ひょう》に', '｜表《おもて》の': '｜表《ひょう》の', '｜表《あら》を': '｜表《ひょう》を', '1｜列《つら》': '1｜列《れつ》',
 'か｜所《ところ》': 'か｜所《しょ》', '｜重《おも》ね': '｜重《かさ》ね',
 '｜今年《こんねん》': '｜今年《ことし》', '｜今日《こんにち》': '｜今日《きょう》', '｜回《まわ》たたく': '｜回《かい》たたく',
 '1｜人分《にんぶん》': '｜1人分《ひとりぶん》', '｜画《が》': '｜画《かく》', 'つ｜分《ふん》': 'つ｜分《ぶん》', '｜回読《かいどく》': '｜回《かい》｜読《よ》',
}
# Kanji taught in grade 1: words written only with these get no furigana.
G1 = set('一右雨円王音下火花貝学気九休玉金空月犬見五口校左三山子四糸字耳七車手十出女小上森人水正生青夕石赤千川先早草足村大男竹中虫町天田土二日入年白八百文木本名目立力林六')
# Grade 2 (160 chars): added from week 4 (agreed with the father; he already reads most of them)
G2 = set('引羽雲園遠何科夏家歌画回会海絵外角楽活間丸岩顔汽記帰弓牛魚京強教近兄形計元言原戸古午後語工公広交光考行高黄合谷国黒今才細作算止市矢姉思紙寺自時室社弱首秋週春書少場色食心新親図数西声星晴切雪船線前組走多太体台地池知茶昼長鳥朝直通弟店点電刀冬当東答頭同道読内南肉馬売買麦半番父風分聞米歩母方北毎妹万明鳴毛門夜野友用曜来里理話')
KNOWN = G1 | G2   # add more characters here as the child learns to read them
def _tok(o, h):
    segs = re.findall(KJ + r'+|[^一-龥々]+', o)
    kana = lambda sg: ''.join(chr(ord(c) - 0x60) if 'ァ' <= c <= 'ヶ' else c for c in sg)
    rx = '^' + ''.join('(.+?)' if re.match(KJ, sg) else re.escape(kana(sg)) for sg in segs) + '$'
    m = re.match(rx, h)
    if not m: return '｜%s《%s》' % (o, h)
    out, gi = [], 0
    for sg in segs:
        if re.match(KJ, sg): gi += 1; out.append('｜%s《%s》' % (sg, m.group(gi)))
        else: out.append(sg)
    return ''.join(out)
def ann(text):
    if not text or not re.search(KJ, text): return text
    keep = []                                   # furigana written by hand stays as written
    def _hold(m): keep.append(m.group(0)); return '\x00%d\x00' % (len(keep) - 1)
    text = re.sub(r'｜[^《｜]*《[^》]*》', _hold, text)
    s = _ann(text)
    s = re.sub(r'｜([^《｜]+)《[^》]+》', lambda m: m.group(1) if all(c in KNOWN or not re.match(KJ, c) for c in m.group(1)) else m.group(0), s)
    return re.sub(r'\x00(\d+)\x00', lambda m: keep[int(m.group(1))], s)
def _ann(text):
    out = []
    for p in re.split(r'(【[^】]*】|\{\}|｜[^《]*《[^》]*》|\n)', text):
        if not p: continue
        if p[0] in '【｜' or p in ('{}', '\n'): out.append(p); continue
        # only Japanese runs go through the dictionary; digits, symbols and spaces pass through untouched
        for q in re.split(r'([ぁ-んァ-ヶー一-龥々]+)', p):
            if not re.search(KJ, q): out.append(q); continue
            for t in _k.convert(q):
                out.append(_tok(t['orig'], t['hira']) if re.search(KJ, t['orig']) else t['orig'])
    s = ''.join(out)
    for a, b in FIX.items(): s = s.replace(a, b)
    s = re.sub(r'(?<![0-9０-９])1｜人《にん》', '｜1人《ひとり》', s)
    s = re.sub(r'(?<![0-9０-９])2｜人《にん》', '｜2人《ふたり》', s)
    s = re.sub(r'(?<![0-9０-９])｜人《にん》', '｜人《ひと》', s)
    return s
def strip(text):
    return re.sub(r'｜([^《｜]+)《[^》]+》', r'\1', text)
def ann_week(w):
    """Annotate one week document in place. English sections/items and answer keys are skipped."""
    def sec(s):
        if s.get('en'): return
        if s.get('note'): s['note'] = ann(s['note'])
        h = s.get('h') or ''
        if h:
            lead = h[0] if re.match(r'^[一二三四五六七八九十]　', h) else ''   # section number of a test
            body = h[len(lead):]
            cut = body.find('（') if '漢字（' in body else -1            # do not give away the day's kanji
            s['h'] = lead + (ann(body) if cut < 0 else ann(body[:cut]) + body[cut:])
        if s.get('passage'): s['passage'] = [ann(p) for p in s['passage']]
        for it in s.get('items', []):
            if it.get('en'): continue
            for k in ('sub', 'q', 'tpl', 'why', 'tip', 'rubric_child'):
                if it.get(k): it[k] = ann(it[k])
            if it.get('work'): it['work']['label'] = ann(it['work']['label'])
    for d in w.get('days', []):
        for s in d.get('sections', []): sec(s)
    if w.get('test'):
        for s in w['test'].get('sections', []): sec(s)
    return w
