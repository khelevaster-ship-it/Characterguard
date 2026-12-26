"""Prove each v0.4 kit test by breaking its feature on purpose: apply one change to the code, run the test that guards it,
expect it to FAIL, then put the code back. python evidence/v0.4/prove_breaks.py"""
import os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
C = 'characterguard/'
BREAKS = [  # (proof id, test, file, old text, new text)
    ('K10', 'SceneReading', C + 'story.py', "line = re.sub(r\"^\\([^)]*\\)\\s*\", '', line).strip()", "line = line.strip()"),
    ('K11', 'CardRules.test_never_word_is_must_fix', C + 'cards.py', "if w and ' ' + _norm(w) + ' ' in low:", "if False:"),
    ('K12', 'CardRules.test_copied_lines', C + 'cards.py', "for e in earlier:", "for e in []:"),
    ('K13', 'CardRules.test_missing_point_is_pointed_at', C + 'cards.py', "out.append({'scene': sc, 'point': i, 'text': p})", "pass"),
    ('K14', 'Record.test_each_kind_is_caught', C + 'record.py', "out.append(_p(sc, 'dead', f\"{p} is here but died earlier\", n))", "pass"),
    ('K15', 'Record.test_each_kind_is_caught', C + 'record.py', "elif need is not None and gap < need:", "elif False:"),
    ('K16', 'Record.test_each_kind_is_caught', C + 'record.py', "if key in st.facts and st.facts[key][1] != val and not changed:", "if False:"),
    ('K17', 'Record.test_a_false_claim_is_not_a_contradiction', C + 'record.py', "elif kind == 'claims':\n                # A claim", "elif kind == 'claims':\n                out.append(_p(sc, 'claim', data, n))\n                # A claim"),
    ('K18', 'Record.test_changed_fact_with_reason_is_fine', C + 'record.py', "and not changed:", ":"),
    ('K19', 'Record.test_brief_against_record', C + 'record.py', "elif h not in b['who']:", "elif False:"),
    ('K20', 'EndPass.test_unpaid_unused_vanished', C + 'record.py', "if s in st.paid: continue", "continue"),
    ('K21', 'EndPass.test_ten_list', C + 'record.py', "soon = [s for s in open_setups(st, now) if s[2] and num(s[2]) - num(now) <= gap]", "soon = []"),
    ('K22', 'Casting.test_grid', C + 'casting.py', "if diff < 3: out['close_pairs'].append((a, b, diff))", "pass"),
    ('K23', 'Casting.test_audition_report', C + 'casting.py', "r['never'] = [w for w in card.never if ' ' + w + ' ' in low]", "r['never'] = []"),
    ('K24', 'Casting.test_voice_and_sound_alike_off_by_default', C + 'kit_files/story/settings.txt', "voice_check = off", "voice_check = on"),
    ('K25', 'Phrases.test_phrase_list_and_habits_by_speaker', C + 'storykit.py', "for h in phrases.scene_hits(rows):", "for h in []:"),
    ('K26', 'Phrases.test_switch_off_means_silent', C + 'storykit.py', "if story.on('card_rules'):", "if True:"),
    ('K27', 'Phrases.test_echoes', C + 'phrases.py', "if len(d['who']) >= need", "if len(d['who']) >= 99"),
    ('K28', 'Critic.test_bad_notes_fail', C + 'storykit.py', "if SCORE.search(text):", "if False:"),
    ('K29', 'Critic.test_bad_notes_fail', C + 'storykit.py', "if ADVICE.search(text):", "if False:"),
    ('K30', 'Critic.test_bad_notes_fail', C + 'storykit.py', "if len(spots) > 5:", "if False:"),
    ('K31', 'Critic.test_one_round_only', C + 'storykit.py', "if any(r != '1' for r in rounds) or len(rounds) > 1:", "if False:"),
    ('K32', 'Export.test_every_format_reads_back_the_same', C + 'storykit.py', "out.append(f\"{who}: {t} #line:{i}\")", "out.append(f\"{who}: {t}. #line:{i}\")"),
    ('K33', 'Report.test_report_lists_and_admits_limits', C + 'storykit.py', "\"- No check measures whether the story is good or reads as human.\"", "\"\""),
    ('K34', 'Commands.test_exit_codes', C + 'kit.py', "return 1 if g['close_pairs'] or g['bad_values'] else 0", "return 0"),
    ('K35', 'Phrases.test_phrase_list_and_habits_by_speaker', C + 'storykit.py', "for who, hits in phrases.habits_by_speaker(rows).items():", "for who, hits in {}.items():"),
    ('K36', 'RecordAsWritersWriteIt.test_note_after_dashes_on_has_line', C + 'record.py', "data = re.sub(r\"\\s+--\\s.*$\", '', data)", "pass"),
    ('K37', 'RecordAsWritersWriteIt.test_first_appearance_is_a_record_gap_not_a_conflict', C + 'record.py', "if first and cur is None and verb in ('takes', 'gives', 'drops', 'loses'):", "if False:"),
    ('K38', 'RecordAsWritersWriteIt.test_knows_line_with_several_names', C + 'record.py', "for q in _names(p):                  # \"knows: RUNA, PELL F12\"", "for q in [p]:                  # \"knows: RUNA, PELL F12\""),
    ('K39', 'RecordAsWritersWriteIt.test_a_claim_can_be_heard', C + 'record.py', "if f and f not in st.fact_text: st.fact_text[f] = ('claim', rest)", "pass"),
    ('K40', 'NoCard.test_speaker_without_a_card_is_named', C + 'storykit.py', "for who in sorted({w for w, _, _ in rows if w != 'NARRATION'} - set(story.cards)):", "for who in []:"),
    ('K41', 'Critic.test_revised_away_quote_needs_the_log', C + 'storykit.py', "and norm(q).strip() not in norm(log_text):", ":"),
    ('K42', 'BriefNone.test_none_means_no_objects', C + 'story.py', "if x.strip() and x.strip().lower() not in NOTHING]", "if x.strip()]"),
    ('K43', 'ActionBeats.test_beat_heavy_narration_is_noted', C + 'storykit.py', "if b and b[2]:", "if False:"),
    ('K45', 'Reveal.test_tease_then_reveal_is_a_note', C + 'storykit.py', "            for h in habits.find_reveals(line):", "            for h in []:"),
    ('K44', 'Devices.test_repeated_devices_reach_the_report', C + 'storykit.py', "    if dv and dv['flag']:", "    if False:"),
]

def run(test):
    r = subprocess.run([sys.executable, '-m', 'unittest', f'tests.test_story.{test}'], cwd=ROOT, capture_output=True, text=True)
    return r.returncode == 0

if __name__ == '__main__':
    bad = 0
    for pid, test, f, old, new in BREAKS:
        p = os.path.join(ROOT, f); orig = open(p, encoding='utf-8').read()
        if orig.count(old) != 1:
            print(f"{pid}: break text not found once in {f}"); bad += 1; continue
        open(p, 'w', encoding='utf-8').write(orig.replace(old, new))
        try: passed = run(test)
        finally: open(p, 'w', encoding='utf-8').write(orig)
        print(f"{pid} {test}: {'STILL PASSES (not proven)' if passed else 'fails as it should'}")
        bad += passed
    print('all proven' if not bad else f'{bad} not proven'); sys.exit(1 if bad else 0)
