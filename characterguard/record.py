"""The story record check (kit step 4) and the end-of-story pass (step 5).

The record (record.txt) is a list of plain lines the writer adds after each scene: who is where, facts, who knows what,
who holds what, claims, set-ups and pay-offs. This module replays it scene by scene and lists what can't be true:
a speaker who isn't there or is dead, a journey faster than the travel table, an object taken from someone who doesn't
hold it, a keyed fact changed without a reason, someone acting on a fact they were never given, someone marked unaware
who already knows, a pay-off with no set-up or paid twice, a set-up overdue. It only knows what the writer wrote into
the record; it never judges meaning. AI-made (Claude), 2026."""
import re
from .story import norm_name, speech

def _names(s):
    return [norm_name(x) for x in re.split(r"[,;]|\band\b", s) if x.strip()]

TIME = re.compile(r"day\s*(\d+)(?:\s+(\d{1,2})(?::(\d{2}))?)?", re.I)

def parse_time(s):
    """'day 3 18:30' -> minutes since day 1 00:00; None if no day is given."""
    m = TIME.search(s or '')
    if not m: return None
    return (int(m.group(1)) - 1) * 1440 + int(m.group(2) or 0) * 60 + int(m.group(3) or 0)

def parse(text):
    """Blocks of entries: [{'scene': id or 'start', 'when': minutes, 'where': place, 'line': n, 'entries': [(kind, data, n)]}]"""
    blocks, cur = [], None
    for n, raw in enumerate(text.splitlines(), 1):
        s = raw.strip()
        if not s or s.startswith('#'): continue
        if re.fullmatch(r"start", s, re.I):
            cur = {'scene': 'start', 'when': None, 'where': '', 'line': n, 'entries': []}; blocks.append(cur); continue
        m = re.match(r"scene\s+(\w+)\s*\|\s*([^|]*)\|\s*(.*)$", s, re.I)
        if m:
            cur = {'scene': m.group(1), 'when': parse_time(m.group(2)), 'where': m.group(3).strip().lower(), 'line': n, 'entries': []}
            blocks.append(cur); continue
        m = re.match(r"([a-z\-]+)(?:\s+([FS]\d+))?\s*:\s*(.*)$", s, re.I)
        if not m:
            continue
        if cur is None:
            cur = {'scene': 'start', 'when': None, 'where': '', 'line': n, 'entries': []}; blocks.append(cur)
        cur['entries'].append((m.group(1).lower(), (m.group(2), m.group(3).strip()), n))
    return blocks

class State:
    def __init__(self):
        self.place, self.seen_at, self.alive_dead = {}, {}, set()
        self.holder, self.facts, self.fact_text = {}, {}, {}
        self.knows, self.partly, self.unaware = {}, {}, {}
        self.setups, self.paid = {}, {}
        self.last_scene, self.first_scene = {}, {}
        self.objects_seen = {}

def _who_fact(data):
    m = re.match(r"\s*(.+?)\s+(F\d+)\b\s*(.*)$", data)
    return (norm_name(m.group(1)), m.group(2), m.group(3)) if m else (None, None, data)

class Problem(dict):
    """{'scene', 'kind', 'text', 'line'}; must=True for a conflict the revise round must fix."""

def _p(scene, kind, text, line=None, must=True):
    return Problem(scene=scene, kind=kind, text=text, line=line, must=must)

def replay(story, upto=None, travel=None):
    """Replay the record; returns (state, problems). `upto` stops after that scene's block."""
    travel = story.travel if travel is None else travel
    st, out = State(), []
    blocks = parse(story.record_text)
    for b in blocks:
        sc, where, when = b['scene'], b['where'], b['when']
        here = []
        for kind, (tag, data), n in b['entries']:
            if kind == 'here':
                at = re.split(r"\s*@\s*", data)
                ppl, place = _names(at[0]), (at[1].lower() if len(at) > 1 else where)
                for p in ppl:
                    if p in st.alive_dead:
                        out.append(_p(sc, 'dead', f"{p} is here but died earlier", n))
                    prev, t0 = st.place.get(p), st.seen_at.get(p)
                    if sc != 'start' and prev and place and prev != place and when is not None and t0 is not None:
                        need, gap = travel.get((prev, place)), (when - t0) / 60
                        if gap < 0:
                            out.append(_p(sc, 'time', f"scene time goes backwards for {p} ({gap:+.1f} h)", n, must=False))
                        elif need is not None and gap < need:
                            out.append(_p(sc, 'travel', f"{p} was at {prev} {gap:g} h before; the trip to {place} takes {need:g} h", n))
                        elif need is None and gap == 0:
                            out.append(_p(sc, 'two places', f"{p} is at {prev} and {place} at the same time", n))
                    st.place[p] = place
                    if when is not None: st.seen_at[p] = when
                    if sc != 'start':
                        st.last_scene[p] = sc; st.first_scene.setdefault(p, sc)
                    here.append(p)
            elif kind == 'arrives':
                for p in _names(data):
                    if p in st.alive_dead: out.append(_p(sc, 'dead', f"{p} arrives but died earlier", n))
                    st.place[p] = where; here.append(p)
                    if when is not None: st.seen_at[p] = when
                    st.last_scene[p] = sc; st.first_scene.setdefault(p, sc)
            elif kind == 'leaves':
                m = re.match(r"(.+?)\s*(?:->|→|\bto\b)\s*(.+)$", data)
                p, dest = (norm_name(m.group(1)), m.group(2).strip().lower()) if m else (norm_name(data), '')
                if p not in here and sc != 'start':
                    out.append(_p(sc, 'not here', f"{p} leaves but isn't listed as here", n))
                if dest: st.place[p] = dest
                if when is not None: st.seen_at[p] = when
            elif kind == 'dies':
                for p in _names(data): st.alive_dead.add(p)
            elif kind == 'fact':
                m = re.match(r"([\w.]+)\s*=\s*([^(]+?)\s*(\(changed:[^)]*\))?\s*$", data, re.I)
                if not m or not tag:
                    out.append(_p(sc, 'format', f"fact line not read: '{data}' (write: fact F1: anna.age = 40)", n, must=False)); continue
                key, val, changed = m.group(1).lower(), m.group(2).strip().lower(), m.group(3)
                if tag in st.fact_text and st.fact_text[tag][0] != key:
                    out.append(_p(sc, 'fact number', f"{tag} is used twice ({st.fact_text[tag][0]} and {key})", n))
                if key in st.facts and st.facts[key][1] != val and not changed:
                    out.append(_p(sc, 'fact changed', f"{key} was '{st.facts[key][1]}' ({st.facts[key][0]}) and is now '{val}' with no '(changed: why)'", n))
                st.facts[key] = (tag, val); st.fact_text[tag] = (key, val)
            elif kind in ('knows', 'knows-part'):
                p, f, _ = _who_fact(data)
                if not f:
                    out.append(_p(sc, 'format', f"knows line not read: '{data}' (write: knows: BEN F9 -- how)", n, must=False)); continue
                if f not in st.fact_text:
                    out.append(_p(sc, 'unknown fact', f"{p} learns {f}, but {f} isn't a fact yet", n, must=False))
                for q in _names(p):                  # "knows: RUNA, PELL F12" names several people (trial T1)
                    if q in st.unaware.get(f, set()) and kind == 'knows':
                        st.unaware[f].discard(q)      # learning it now is the point of marking them unaware
                    (st.knows if kind == 'knows' else st.partly).setdefault(q, set()).add(f)
            elif kind == 'unaware':
                p, f, _ = _who_fact(data)
                if f and f in st.knows.get(p, set()):
                    out.append(_p(sc, 'knowledge', f"{p} is marked unaware of {f} but learned it earlier", n))
                if f: st.unaware.setdefault(f, set()).add(p)
            elif kind == 'shows':
                p, f, _ = _who_fact(data)
                if f and f not in st.knows.get(p, set()):
                    part = f in st.partly.get(p, set())
                    out.append(_p(sc, 'knowledge', f"{p} acts on {f} but " + ("only knows part of it" if part else "was never given it"), n, must=not part))
            elif kind == 'has':
                data = re.sub(r"\s+--\s.*$", '', data)      # a note after " -- " is for people (trial T1: writers add them)
                m = re.match(r"(.+?)\s+(holds|takes|finds|drops|gives|loses)\s+([A-Z][\w '\-]*?)(?:\s+(?:from|to)\s+(.+))?\s*$", data)
                if not m:
                    out.append(_p(sc, 'format', f"has line not read: '{data}' (write: has: ANNA takes KEY from BEN)", n, must=False)); continue
                p, verb, obj, other = norm_name(m.group(1)), m.group(2), norm_name(m.group(3)), m.group(4)
                other = norm_name(other) if other else None
                cur = st.holder.get(obj)
                first = obj not in st.objects_seen
                st.objects_seen.setdefault(obj, []).append(sc)
                if first and cur is None and verb in ('takes', 'gives', 'drops', 'loses'):
                    # The record never said who had it: a gap in the record, not in the story (trial T1).
                    out.append(_p(sc, 'object', f"{obj} first appears here and the record never said who held it; add 'has: {p} holds {obj}' to the start block or before this line", n, must=False))
                    st.holder[obj] = '(lost)' if verb in ('drops', 'loses', 'gives') else p
                    continue
                if verb == 'takes':
                    if other and cur != other:
                        out.append(_p(sc, 'object', f"{p} takes {obj} from {other}, but " + (f"{cur} holds it" if cur else "nobody holds it"), n))
                    elif not other and cur and cur != p and cur != '(lost)':
                        out.append(_p(sc, 'object', f"{p} takes {obj}, which {cur} holds; say who from", n, must=False))
                    st.holder[obj] = p
                elif verb == 'gives':
                    if cur != p: out.append(_p(sc, 'object', f"{p} gives {obj} away, but " + (f"{cur} holds it" if cur else "nobody holds it"), n))
                    st.holder[obj] = other or '(lost)'
                elif verb in ('drops', 'loses'):
                    if cur != p: out.append(_p(sc, 'object', f"{p} drops {obj}, but " + (f"{cur} holds it" if cur else "nobody holds it"), n))
                    st.holder[obj] = '(lost)'
                elif verb == 'finds':
                    if cur and cur != '(lost)': out.append(_p(sc, 'object', f"{p} finds {obj}, but {cur} holds it", n))
                    st.holder[obj] = p
                else:
                    if cur and cur not in (p, '(lost)') and sc != 'start':
                        out.append(_p(sc, 'object', f"{p} holds {obj}, but {cur} held it and never gave it up", n))
                    st.holder[obj] = p
            elif kind == 'setup':
                m = re.match(r"(.*?)\s*(?:\|\s*due(?:\s+by)?(?:\s+scene)?\s+(\w+))?\s*$", data, re.I)
                if tag in st.setups: out.append(_p(sc, 'set-up', f"{tag} is set up twice", n, must=False))
                st.setups[tag] = {'text': m.group(1), 'due': m.group(2), 'made': sc}
            elif kind == 'payoff':
                if tag not in st.setups: out.append(_p(sc, 'pay-off', f"pay-off {tag} has no set-up", n))
                elif tag in st.paid: out.append(_p(sc, 'pay-off', f"{tag} is paid twice (first in scene {st.paid[tag]})", n, must=False))
                else: st.paid[tag] = sc
            elif kind == 'claims':
                # A claim may be false: never a contradiction. Its number can still be heard, so knows lines may name it.
                p, f, rest = _who_fact(data)
                if f and f not in st.fact_text: st.fact_text[f] = ('claim', rest)
        b['here'] = here
        if sc != 'start':
            out += _scene_vs_record(story, sc, here)
        if upto is not None and sc == upto: break
    return st, out

def _scene_vs_record(story, sc, here):
    """Speakers in the scene file who the record doesn't put in the scene."""
    out = []
    rows = story.scenes.get(sc)
    if rows is None: return out
    hs = set(here)
    for who in sorted({w for w, _, _ in speech(rows)}):
        if who not in hs:
            out.append(_p(sc, 'not here', f"{who} speaks in scene {sc} but the record doesn't put them there"))
    return out

def check_brief(story, sc):
    """Check a brief against the record as it stands before that scene (kit step: before writing).
    Returns (problems, record lines that touch the scene's people, place and objects)."""
    b = story.briefs.get(sc)
    if not b: return [_p(sc, 'brief', f"no brief for scene {sc}", must=False)], []
    blocks = parse(story.record_text)
    prior = [x for x in blocks if x['scene'] != sc]
    order = [x['scene'] for x in blocks]
    if sc in order: prior = blocks[:order.index(sc)]
    st, _ = _replay_blocks(story, prior)
    out, when = [], parse_time(b['when'])
    for p in b['who']:
        if p in st.alive_dead: out.append(_p(sc, 'dead', f"{p} is in the brief but died earlier"))
        prev, t0 = st.place.get(p), st.seen_at.get(p)
        if prev and b['where'] and prev != b['where'] and when is not None and t0 is not None:
            need = story.travel.get((prev, b['where']))
            if need is not None and (when - t0) / 60 < need:
                out.append(_p(sc, 'travel', f"{p} was at {prev} {(when - t0) / 60:g} h before; the trip to {b['where']} takes {need:g} h"))
    for p, f in b['facts']:
        if f not in st.fact_text:
            out.append(_p(sc, 'unknown fact', f"the brief uses {f}, which isn't in the record yet", must=False)); continue
        who = [p] if p else b['who']
        if p and f not in st.knows.get(p, set()):
            out.append(_p(sc, 'knowledge', f"{p} uses {f} but was never given it"))
        elif not p and not any(f in st.knows.get(x, set()) for x in who):
            out.append(_p(sc, 'knowledge', f"the brief uses {f} but nobody in the scene knows it"))
    for o in b['objects']:
        h = st.holder.get(o)
        if h is None: out.append(_p(sc, 'object', f"the brief uses {o}, which nobody holds yet", must=False))
        elif h not in b['who']: out.append(_p(sc, 'object', f"the brief uses {o}, but {h} holds it" + (" and isn't in the scene" if h != '(lost)' else ""), must=h != '(lost)'))
    keys = set(b['who']) | set(b['objects']) | ({b['where']} if b['where'] else set())
    slice_ = [l for l in story.record_text.splitlines() if l.strip() and not l.strip().startswith('#')
              and any(k and k.lower() in l.lower() for k in keys)]
    return out, slice_

def _replay_blocks(story, blocks):
    from types import SimpleNamespace
    text = '\n'.join(_block_text(story.record_text, b) for b in blocks)
    return replay(SimpleNamespace(record_text=text, travel=story.travel, scenes={}))

def _block_text(text, b):
    lines = text.splitlines()
    start = b['line'] - 1
    end = start + 1
    while end < len(lines) and not re.match(r"\s*(scene\s+\w+\s*\||start\s*$)", lines[end], re.I): end += 1
    return '\n'.join(lines[start:end])

def open_setups(st, now=None):
    """Set-ups not paid: [(S, text, due, made, overdue?)]."""
    def num(x):
        try: return int(re.sub(r"\D", '', x or '') or 0)
        except ValueError: return 0
    out = []
    for s, d in sorted(st.setups.items(), key=lambda kv: num(kv[0])):
        if s in st.paid: continue
        overdue = bool(now and d['due'] and num(d['due']) < num(now))
        out.append((s, d['text'], d['due'], d['made'], overdue))
    return out

def end_pass(story):
    """The end-of-story lists: unpaid set-ups, objects never used again, characters who wanted something and vanished,
    impossible timings. The writer and the person judge each one."""
    st, problems = replay(story)
    ids = [x['scene'] for x in parse(story.record_text) if x['scene'] != 'start']
    last = ids[-1] if ids else None
    out = {'unpaid': open_setups(st), 'unused_objects': [], 'vanished': [], 'timing': [p for p in problems if p['kind'] in ('travel', 'two places', 'time')],
           'problems': problems}
    for obj, scenes in sorted(st.objects_seen.items()):
        word = re.compile(r"\b" + re.escape(obj.lower()) + r"\b")
        used = [k for k in ids if word.search(' '.join(l for _, l, _ in story.scenes.get(k, [])).lower())
                or obj in story.briefs.get(k, {}).get('objects', [])]
        record_scenes = sorted({x for x in scenes if x != 'start'})
        if len(set(used) | set(record_scenes)) <= 1:
            out['unused_objects'].append((obj, (used or record_scenes or ['start'])[0]))
    n = len(ids)
    tail = set(ids[-max(1, n // 3):]) if n >= 6 else set()
    for name, card in sorted(story.cards.items()):
        if card.minor or not card.wants: continue
        seen = st.last_scene.get(name)
        if tail and seen and seen not in tail:
            out['vanished'].append((name, seen, card.wants))
    return out

def ten_list(story, now=None, gap=10):
    """Every ten scenes: set-ups due soon or overdue, and characters not seen for `gap` scenes."""
    st, _ = replay(story)
    ids = [x['scene'] for x in parse(story.record_text) if x['scene'] != 'start']
    now = now or (ids[-1] if ids else None)
    def num(x):
        return int(re.sub(r"\D", '', x or '0') or 0)
    soon = [s for s in open_setups(st, now) if s[2] and num(s[2]) - num(now) <= gap]
    unseen = []
    for name, card in sorted(story.cards.items()):
        if card.minor: continue
        seen = st.last_scene.get(name)
        if seen is None: unseen.append((name, None))
        elif num(now) - num(seen) >= gap: unseen.append((name, seen))
    return {'due': soon, 'unseen': unseen, 'now': now}
