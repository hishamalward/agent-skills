"""Self-check for skills/debugging/scripts/check_claims.py. Run: python3 tests/test_debugging.py"""
import importlib.util
import pathlib

p = pathlib.Path(__file__).resolve().parent.parent / 'skills' / 'debugging' / 'scripts' / 'check_claims.py'
spec = importlib.util.spec_from_file_location('check_claims', p)
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)

bad = '<p>The token probably expired. The user might be on the old release.</p><p>The job should work now.</p>'
found = cc.check(bad)
assert sum('guess with no label' in f for f in found) == 3, found
assert any('no claim has the label' in f for f in found) and any('not checked' in f for f in found), found

good = ('<p>Verified: user 172 is on release 41 (query on the sessions table).</p>'
        '<p>Not verified: the token probably expired. Test: read the refresh log for 30 Oct.</p>'
        '<li>The cost is about 2 cents for each song (estimate, it is likely lower).</li>'
        '<blockquote>"it might be the cache"</blockquote><p>Not checked: Android.</p>')
assert cc.check(good) == [], cc.check(good)
assert cc.check('The cause may be the cache.\nVerified elsewhere.\nNot checked: none.')[0].startswith('guess')
assert not any('guess' in f for f in cc.check('The user said "it might work".\nVerified. Not checked: x.'))
print('ok')
