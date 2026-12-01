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
print('ok')
