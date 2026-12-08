# New-site tracking fixes (pre-live checklist, 2 Dec 2026).
# v29 (live 3 Dec 2026) holds fixes 1-3: imports/v29-new-site-tracking-fixes.json, built from the v28 export.
# This script now reads the v29 export, checks that fixes 1-3 are live, and builds the held fix 4 into
# imports/v30-calendly-book-a-call.json. Import that file only after the Google Ads A/B test ends (10 Dec 2026).
# Run from gtm-lead-tracking/: python -I imports/build_v29_new_site_fixes.py
import copy, json, re, time

src = json.load(open('container/GTM-XXXXXXX_v29.json', encoding='utf-8'))
cv = src['containerVersion']
assert cv['containerVersionId'] == '29', cv['containerVersionId']
tags = {t['tagId']: copy.deepcopy(t) for t in cv['tag']}
trig = {t['triggerId']: copy.deepcopy(t) for t in cv['trigger']}
BLOCK = '75'  # 'Block - not live hostname (staging)'

# 1-3 are live in v29. Live IDs: trigger 78 '#contact CTA' (901 in the v29 file), 77 'phone' (902), tag 79 phone_click (901).
sel = [p['value'] for p in trig['34']['parameter'] if p['key'] == 'elementSelector']
assert sel == ['.message.success, .done-title'], sel
assert trig['78']['name'] == 'Link Click - #contact CTA' and '78' in tags['45']['firingTriggerId']
assert trig['77']['name'] == 'Link Click - phone (tel links)'
assert tags['79']['name'] == 'GA4 - phone_click' and tags['79']['firingTriggerId'] == ['77']

# 4. HELD until the Google Ads A/B test ends (10 Dec 2026): Google Ads "Click Book a call" (tag 22) also fires on
#    trigger 47 Calendly Click, because the new site links straight to calendly.com instead of /book-a-call/.
#    Adding it mid-test could add Primary conversions to variant B only (B has more Calendly links).
#    Not checked yet: which Google Ads action tag 22's label maps to.
assert trig['47']['name'] == 'Calendly Click'
t22 = tags['22']
assert t22['name'] == 'Google Ads Conversion Tracking (Click Book a call)' and '47' not in t22['firingTriggerId']
t22['firingTriggerId'] = t22['firingTriggerId'] + ['47']

# 5. Also in v30 (8 Dec 2026): 'Tag AW' (17) from Google tag destination (dest_aw) to a full Google tag (googtag),
#    so AW-000000000 loads on its own. Data Manager flagged it Urgent: 'Tag stopped sending data'.
aw = tags['17']
assert aw['name'] == 'Tag AW' and aw['type'] == 'dest_aw'
aw['type'] = 'googtag'
aw['parameter'] = [{'type': 'TEMPLATE', 'key': 'tagId', 'value': 'AW-000000000'}]

out_tags = [t22, aw]
for t in out_tags:
    t.pop('fingerprint', None)
    assert BLOCK in t.get('blockingTriggerId', []), t['name']
out_trig = {}
for t in out_tags:  # import refuses tags whose triggers are missing from the file
    for i in t['firingTriggerId'] + t['blockingTriggerId']:
        if int(i) < 2147479553:  # built-in triggers (e.g. Initialization - All Pages) aren't in the export
            out_trig[i] = trig[i]
refs = set(re.findall(r'\{\{([^}]+)\}\}', json.dumps(out_tags + list(out_trig.values()))))
builtin_names = {b['name'] for b in cv['builtInVariable']} | {'_event'}  # {{_event}} = built-in Event
out_vars = [copy.deepcopy(v) for v in cv['variable'] if v['name'] in refs]
assert refs <= builtin_names | {v['name'] for v in out_vars}, refs - builtin_names

out_cv = {k: copy.deepcopy(v) for k, v in cv.items() if k not in ('tag', 'trigger', 'variable', 'customTemplate', 'gtagConfig')}
out_cv.update({'tag': out_tags, 'trigger': list(out_trig.values()), 'variable': out_vars})
for k in ('name', 'description', 'fingerprint'):  # the v29 version name has a ':' that GTM import refuses
    out_cv.pop(k, None)
json.dump({'exportFormatVersion': src['exportFormatVersion'], 'exportTime': time.strftime('%Y-%m-%d %H:%M:%S'),
           'containerVersion': out_cv},
          open('imports/v30-calendly-book-a-call.json', 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
print('tags', [(t['tagId'], t['name'], t['firingTriggerId']) for t in out_tags])
print('triggers', [(t['triggerId'], t['name']) for t in out_trig.values()])
print('variables', [v['name'] for v in out_vars])
