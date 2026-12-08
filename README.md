# GTM lead tracking: A/B form analytics, CRM attribution and offline conversions

The Google Tag Manager work behind lead tracking for a B2B manufacturer's website. It covers WordPress and a page builder, GA4, Google Ads, LinkedIn and a CRM. Everything here is **anonymised**: the client, people, domains, and the account, container and tag IDs are replaced with placeholders (`ClientCo`, `example.com`, `GTM-XXXXXXX`, `AW-000000000`, `G-XXXXXXXXXX`). It holds no client data or metrics.

## What it solves

| Problem | What was built |
|---|---|
| Leads reached the CRM with no source, so paid and organic couldn't be told apart | A Custom HTML tag that captures UTMs and click IDs (gclid, gbraid, wbraid) on landing, keeps them through the session and writes them into the form's hidden fields. The CRM then stores Lead Source / Medium / Campaign / Term. |
| A landing page form A/B test needed more than "submitted or not" | A form interaction listener that pushes `ab_form_view`, `ab_form_start`, `ab_form_submit` (with duration and fields completed), `ab_form_abandon` (last field touched) and `ab_form_error`. Each event carries `ab_test` / `ab_variant` and goes to GA4 as event-scoped dimensions and metrics. It only reads activity: it never blocks a submit or reads field values. |
| Variant B's thank-you panel never triggered the old submit tag | A variant-aware submit trigger and an `ab_test_lead` event that works on both variants. |
| Ad platforms optimised on raw form fills, spam included | Enhanced conversions for leads. A Custom JS variable reads the submitted email for user-provided data. The CRM's qualified leads (spam, test and out-of-scope removed) go back to Google Ads daily through a Sheets → Data Manager import. Each row has a hashed email, click IDs and an Order ID for dedupe. |
| Staging and copies of the site sent live conversions | One blocking trigger, `Block - not live hostname (staging)`, added as an exception on every tag. |
| The site moved to Calendly links instead of a booking page | A Calendly click trigger for the booking conversion. It was held until the A/B test ended, because variant B had more Calendly links and would have gained conversions mid-test. |
| Data Manager reported "Tag stopped sending data" while conversions were still recording | The Ads ID was set up as a *Google tag destination* that rode on the GA4 Google tag, so the Ads Google tag never loaded on its own. Making it a full Google tag (`googtag`) fixes this. |

## Repo layout

- `custom-html/`: the Custom HTML tags, pulled out of the container so they're readable and diffable.
  - `attribution-capture-fill-hidden-fields-v2.html`: UTM and click ID capture into the form's hidden fields (v1 kept for comparison).
  - `ab-form-interaction-listener.html`: the A/B form listener (view / start / submit / abandon / error, retries until the form exists).
  - `chtml-iframe-form-liestner.html`, `chtml-leisner-calendly-meeting-booking.html`: listeners for the iframe form and Calendly bookings.
- `custom-js/cjs-submitted-form-email.js`: the email variable used for enhanced conversions.
- `imports/`: GTM merge-import files, one per release (A/B variant, form interaction, form mode / budget / contact method, variant in every push, new-site fixes, Calendly + Google tag). Import with Admin → Import Container → Merge.
  - `build_*.py`: build an import file from a full container export and check the live state with asserts before writing it. Full exports aren't in this showcase, so the scripts show the method and won't run as is.
- `tests/test-ab-listener.js`: a Node test that runs the A/B listener against a fake DOM and checks the events and variants it pushes.

```
node tests/test-ab-listener.js   # prints ALL OK
```

## Decisions worth noting

- **One Primary conversion per lead.** Two account-default goals with Primary actions count the same lead twice: once from the website tag and once from the CRM import. When the CRM import becomes the bidding signal, the website form action moves to Secondary in the same change.
- **Primary vs Secondary doesn't change matching.** Match rate comes from the hashed email and click IDs. Primary only decides whether Smart Bidding learns from the conversion.
- **Offline imports lag.** The import only sends leads older than 48 hours, so the last 2–3 days always look light.
- **No conversion changes during an A/B test.** Anything that could add conversions to one variant waits until the test ends.
- **Import files instead of hand edits.** Every change ships as a small merge-import built from the live export, so it can be reviewed, diffed and re-applied.
