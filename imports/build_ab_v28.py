# Builds imports/ab-v28-variant-in-push.json from the v27 source import (block-non-live-hostname.json)
# and the edited listener in custom-html/. Run from gtm-lead-tracking/: python -I imports/build_ab_v28.py
import copy, json, time

LISTENER = 'cHTML - AB form interaction listener (Landing Page)'
src = json.load(open('imports/block-non-live-hostname.json', encoding='utf-8'))
cv = src['containerVersion']
html = open('custom-html/ab-form-interaction-listener.html', encoding='utf-8').read()

tag = copy.deepcopy(next(t for t in cv['tag'] if t['name'] == LISTENER))
for p in tag['parameter']:
    if p['key'] == 'html':
        p['value'] = html
tag['notes'] = ('Read-only listener: pushes ab_form_* events, each with ab_test and ab_variant (v28). '
                'Source: custom-html/ab-form-interaction-listener.html. Remove after the test.')

needed = set(tag['firingTriggerId']) | set(tag.get('blockingTriggerId', []))
triggers = [copy.deepcopy(t) for t in cv['trigger'] if t['triggerId'] in needed]
assert {t['triggerId'] for t in triggers} == needed, 'missing a referenced trigger'

out_cv = {k: copy.deepcopy(v) for k, v in cv.items() if k not in ('tag', 'trigger', 'variable', 'customTemplate', 'folder', 'gtagConfig')}
out_cv['tag'] = [tag]
out_cv['trigger'] = triggers
out = {'exportFormatVersion': src['exportFormatVersion'],
       'exportTime': time.strftime('%Y-%m-%d %H:%M:%S'),
       'containerVersion': out_cv}
json.dump(out, open('imports/ab-v28-variant-in-push.json', 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
print('tag', tag['tagId'], 'firing', tag['firingTriggerId'], 'blocking', tag.get('blockingTriggerId'),
      'triggers', [(t['triggerId'], t['name']) for t in triggers],
      'builtins', [b['name'] for b in out_cv.get('builtInVariable', [])])
