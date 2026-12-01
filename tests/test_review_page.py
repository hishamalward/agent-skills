"""Self-check for skills/review-page/scripts/check_page.py. Run: python3 tests/test_review_page.py"""
import importlib.util
import pathlib

root = pathlib.Path(__file__).resolve().parent.parent / 'skills' / 'review-page'
spec = importlib.util.spec_from_file_location('check_page', root / 'scripts' / 'check_page.py')
cp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cp)

kit = (root / 'assets' / 'page.html').read_text()
assert cp.check(kit) == [], cp.check(kit)

prose = ' '.join(['word'] * 200)
bad = f'<h2>Findings</h2><p>{prose}</p><p>Update: as in Phase 1 of revision 4, your decision. See <code>clean/</code>.</p>'
found = ' | '.join(cp.check(bad))
for want in ('no <title>', 'no <h1>', 'no visual part in the page', 'section "Findings"', 'paragraph of 200 words',
             'Phase 1', 'revision 4', 'update:', 'no numbered list', 'clean/'):
    assert want in found, (want, found)

good = '<title>T</title><h1>Claim</h1><h2>Findings</h2><p>' + prose + '</p><div class="ba"></div>'
assert not any('section' in f for f in cp.check(good.replace(prose, ' '.join(['w'] * 60))))
# the Claude Code hook: silent for other files, findings as context for a review page
import json, subprocess, sys, tempfile, os
hook = str(root / 'scripts' / 'hook_claude_code.py')
def run(path):
    return subprocess.run([sys.executable, hook], input=json.dumps({'tool_name': 'Write', 'tool_input': {'file_path': path}}),
                          capture_output=True, text=True).stdout
with tempfile.TemporaryDirectory() as d:
    os.makedirs(d + '/scratchpad'); os.makedirs(d + '/src')
    for sub in ('scratchpad', 'src'):
        open(f'{d}/{sub}/p.html', 'w').write(bad)
    assert run(f'{d}/src/p.html') == ''
    out = json.loads(run(f'{d}/scratchpad/p.html'))['hookSpecificOutput']
    assert out['hookEventName'] == 'PostToolUse' and 'no visual part' in out['additionalContext']
    open(f'{d}/scratchpad/k.html', 'w').write(kit)
    assert run(f'{d}/scratchpad/k.html') == ''
print('ok')
