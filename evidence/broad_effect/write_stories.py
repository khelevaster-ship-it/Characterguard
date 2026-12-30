"""Writes the pilot stories (PASSLINES_broad_effect.md). One fresh session per call; writers see only the prompt built here.
  python evidence/broad_effect/write_stories.py claude MODEL_ID OUT_DIR ARM[,ARM]     Claude Code, headless, no tools, no project files
  python evidence/broad_effect/write_stories.py local GGUF_FILE OUT_DIR ARM[,ARM]      llama_cpp
Stories go to OUT_DIR/MODEL/ARM/PNN.R.txt, filled sheets beside them as PNN.R.sheets.md, usage to OUT_DIR/MODEL/log.jsonl.
A story that already exists is skipped, so a stopped run can be started again."""
import concurrent.futures as cf, json, os, re, subprocess, sys, tempfile, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'characterguard', 'kit_files')
read = lambda *p: open(os.path.join(*p), encoding='utf-8').read().strip()
SYSTEM, EFFORT, REPEATS = 'You are a fiction writer.', 'medium', (1, 2)
GUIDE = {'lookalike': (read(HERE, 'lookalike_advice.md'), read(HERE, 'lookalike_sheet.md')),
         'kit': (read(KIT, 'CRAFT.md'), read(KIT, 'story', 'cast', '_TEMPLATE.md'))}

def material(p):
    who = '\n'.join(f"- {c['name']}: {c['facts']} {c['wants']}" for c in p['characters'])
    return (f"Place: {p['place']}\nCharacters:\n{who}\nSituation: {p['situation']}\nMust appear in the scene:\n" +
            '\n'.join('- ' + m for m in p['must_include']))

def sheet_prompt(p, arm):
    return (f"Below is the material for a scene with two characters. Fill in one sheet for each character, using the template. Fill every "
            f"line, inventing what the material doesn't give, and write five to eight sample lines for each. Return only the two sheets."
            f"\n\nMATERIAL\n{material(p)}\n\nTEMPLATE\n{GUIDE[arm][1]}")

def scene_prompt(p, arm, sheets):
    guide = '' if arm == 'plain' else f"Read this guide first and write to it.\n\nGUIDE\n{GUIDE[arm][0]}\n\nCHARACTER SHEETS\n{sheets}\n\n"
    return (f"{guide}Write one scene from the material below.\n- Between 900 and 1,100 words.\n- Ordinary story prose, past tense, third person, "
            f"told from {p['viewpoint']}'s side.\n- About half of it dialogue, in double quotation marks.\n- The three things listed must appear.\n"
            f"- Return only the scene: no title, headings or notes.\n\nMATERIAL\n{material(p)}")

def claude(model):
    def ask(prompt, seed):
        with tempfile.TemporaryDirectory() as d:   # an empty folder: no project files to find
            r = subprocess.run(['claude', '-p', '--model', model, '--effort', EFFORT, '--system-prompt', SYSTEM, '--tools', '', '--setting-sources', '',
                                '--strict-mcp-config', '--disable-slash-commands', '--no-session-persistence', '--output-format', 'json'],
                               input=prompt, capture_output=True, text=True, timeout=600, cwd=d)
        j = json.loads(r.stdout)
        if j.get('is_error') or list(j['modelUsage']) != [model]: raise RuntimeError(str(j.get('result'))[:200] + str(list(j.get('modelUsage', {}))))
        return j['result'], {'out': j['usage']['output_tokens'], 'list_usd': round(j['total_cost_usd'], 5)}
    return ask

def local(gguf):
    from llama_cpp import Llama
    m = Llama(gguf, n_ctx=8192, n_threads=4, verbose=False); lock = threading.Lock()
    def ask(prompt, seed):
        with lock:
            if 'qwen' in gguf.lower():   # its own chat form with an empty thinking block, as in the step 1 model trials
                r = m.create_completion(f"<|im_start|>system\n{SYSTEM}<|im_end|>\n<|im_start|>user\n{prompt}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n",
                                        temperature=0.8, top_p=0.95, seed=seed, max_tokens=2600, stop=['<|im_end|>'])
                r['choices'][0]['message'] = {'content': r['choices'][0]['text']}
            else:
                r = m.create_chat_completion(messages=[{'role': 'system', 'content': SYSTEM}, {'role': 'user', 'content': prompt}],
                                             temperature=0.8, top_p=0.95, seed=seed, max_tokens=2600)
        t = r['choices'][0]['message']['content']
        return re.sub(r'(?s)^.*?</think>\s*', '', t) if '</think>' in t else t, {'out': r['usage']['completion_tokens'], 'stop': r['choices'][0]['finish_reason']}
    return ask

def main(kind, model, out, arms):
    ask = claude(model) if kind == 'claude' else local(model)
    base = os.path.join(out, model if kind == 'claude' else os.path.basename(model).replace('.gguf', '')); os.makedirs(base, exist_ok=True)
    def log(**k):
        with open(os.path.join(base, 'log.jsonl'), 'a', encoding='utf-8') as f: f.write(json.dumps(k) + '\n')
    def one(job):
        arm, p, rep = job; d = os.path.join(base, arm); os.makedirs(d, exist_ok=True); f = os.path.join(d, f"{p['id']}.{rep}.txt")
        if os.path.exists(f): return
        for attempt in (1, 2, 3):
            try:
                t0 = time.time(); seed = int(p['id'][1:]) * 100 + rep * 10 + ('plain', 'lookalike', 'kit').index(arm); sheets = ''
                if arm != 'plain':
                    s = f[:-4] + '.sheets.md'
                    if not os.path.exists(s):
                        sheets, u = ask(sheet_prompt(p, arm), seed); open(s, 'w', encoding='utf-8').write(sheets); log(what='sheets', arm=arm, id=p['id'], rep=rep, **u)
                    sheets = read(s)
                t, u = ask(scene_prompt(p, arm, sheets), seed)
                if len(t.split()) < 300: raise RuntimeError('short: ' + t[:120])
                open(f, 'w', encoding='utf-8').write(t); log(what='scene', arm=arm, id=p['id'], rep=rep, words=len(t.split()), seconds=round(time.time() - t0), **u); return
            except Exception as e:
                log(what='error', arm=arm, id=p['id'], rep=rep, attempt=attempt, error=str(e)[:300]); time.sleep(20 * attempt)
    packets = json.load(open(os.path.join(HERE, 'packets.json'), encoding='utf-8'))
    jobs = [(a, p, r) for a in arms for r in REPEATS for p in packets]
    with cf.ThreadPoolExecutor(6 if kind == 'claude' else 1) as ex: list(ex.map(one, jobs))

if __name__ == '__main__': main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(','))
