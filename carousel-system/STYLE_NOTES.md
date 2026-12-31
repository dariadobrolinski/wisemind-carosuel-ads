# WiseMind TikTok carousel context pack (v0.4, 2026-12-03)

Standing instructions for any run (Claude scheduled task, or another model) that writes, renders and posts a WiseMind TikTok carousel.
Source of truth for facts: `BRAND_STYLE.md` (look), `CURRICULUM.md` (what the app teaches and marketing rules), `APP_LAYOUT.md` (screens). When this pack and those docs disagree on app facts, the docs win. This pack wins on carousel format and style, because Daria set those rules after the docs were written.

## 0. Daria's standing rules (she has repeated these; do not break them)
1. 4 slides or fewer. Short carousels do far better. Typical: hook, 1-2 content slides, CTA.
2. Slide 1 must be a real hook: one big, bold, emotional line (about 100-124px), with one or two accent words in berry. No tiny label above it, no "Swipe" text.
3. No slide counters (TikTok shows them) and no small eyebrow labels at the top of slides.
4. Eye-catching visuals and wording, but each content slide still needs real information: name, short description, example. Not just a headline. (She said v2 felt thin until descriptions were added.)
5. Content must be vertically centered on the slide. Check by measurement (dark-pixel bounding box centered on H/2), not by eye.
6. Do not give away the app's lessons or exercises. Teach what something is, when it applies, how to recognise it. Never the steps, acronym how-tos, exercises or "Take this with you" lines.
7. NEVER use texting, text messages or phone-notification scenarios as hooks or examples (she has asked repeatedly). The word "text" appears only in "call or text 988".
8. No boxes or cards. Open layouts; type and color do the work. The only framed element allowed is the App Store screenshot on the last slide.
9. Warm orange / pink / purple palette (apricot, blush, rose, lavender). Not green-led.
10. Last slide is always the App Store listing screenshot (cta.png) with a short CTA heading and the safety footnote.
11. Captions and titles are personable and friendly, at most ONE emoji in the whole caption (use a single leaf, 🌿). More emojis read as cringe.
12. Do not repeat a topic already posted (see Posted log). Never use the word "free".

## 1. Facts to keep right
- 30 DBT skills in 4 modules: Mindfulness (8), Distress Tolerance (6), Emotion Regulation (7), Interpersonal Effectiveness (9). Content follows Marsha Linehan's DBT Skills Training Manual (2nd ed., 2015).
- Lesson arc: reading cards, mood check-in, one interactive exercise, mood check-in, takeaway. Onboarding is a short quiz that recommends a starting module and daily time. No "tracks".
- Tabs: Home, Learn, SOS (always red), Progress, Journals. SOS defaults to 988 (US).
- Membership: monthly or yearly with a 1-week trial. No free tier for lessons. Quote no prices. Never say "free".
- WiseMind is skill practice, not therapy. It does not diagnose, treat or replace a clinician.
- Name: WiseMind (one word). Website: dbtwisemind.com. App Store tagline: "WiseMind: DBT in your pocket".

## 2. Look (renderer: make_carousel.py in this repo)
- Canvas 1080x1440 (3:4), PNG. Lexend only (Medium 500 headlines, Regular body, SemiBold small caps tags). Sentence case.
- Charcoal #3D3A35 text, secondary #6F6961, no pure black or white. Accent word color berry #A05C74. Emotion-themed text terracotta #9A573F, reasonable/cool text slate #5F718A, plum #675879.
- Backgrounds: grain gradients with blooms of apricot #F7C9A2, pink #F3C3D3, lavender #D9C8F0, blush #EBC9BC, sky #BED6F2 on cream #F4EDE1. Variants: dawn (hook, CTA), ember, cool, split (warm top, cool bottom), blend (apricot + lavender + pink).
- Slide types in the renderer:
  - hook: huge headline, *asterisks* mark accent words, optional one-line sub, WiseMind mark and dbtwisemind.com at the bottom.
  - split: two stacked blocks (name, small-caps tag, one-line description, example thought in the block color), group vertically centered.
  - venn: two overlapping circles (apricot and lavender, glowing cream overlap) with labels, heading above, 2-3 line description below, group centered.
  - cta: heading with an accent, one line of text, rounded App Store screenshot with soft plum shadow, safety footnote, mark and URL.
  - stat (added 2026-12-03): one big berry number or figure, a label (accent words with *asterisks*), a detail line, and an optional honest-limit note. Fields: number, label, detail, note, bg, num_size. Use for a study's headline figure.
  - points (added 2026-12-03): heading plus 2-3 items, each a colored lead-in and one plain line. Fields: heading, items[{head, body}], bg. Use for "what it is / what it isn't", "three findings", myth vs fact.
  - split also works for myth vs fact (top block = the claim, bottom = what the research found).
  - See stat-example.json for a tested 4-slide spec (hook, stat, points, cta). Vertical centering of stat and points was measured at about 725-733 (target 720).
- Add other new slide types (comparison, "when to use which" map, myth vs fact, flow) in the same open style. Keep one idea per slide.
- Always render, build a contact sheet, and look at it before posting. Check for text overlapping shapes, bad wraps (single-word last lines), and centering.

## 3. Voice
- Plain, warm, second person, like a friend who knows DBT. Validating, never hype. Short lines.
- Hooks: a feeling or tension people recognise ("Your heart says panic. Your head says it's fine."), not a lesson title. Not texting.
- Titles: up to 90 characters, no hashtags, keyword-rich and conversational ("Heart says panic, head says it's fine? The 3 states of mind in DBT").
- Captions: friendly opener, one line explaining the idea with the DBT term, a question that invites comments ("Which one are you in today? Tell me in the comments."), one line on WiseMind, "skill practice, not therapy", the 988 line, then exactly 5 hashtags at the end: #mentalhealth + 2-3 niche (#DBT #DBTskills #emotionregulation ...) + #WiseMind.

## 4. Hard rules (safety and accuracy)
- No claims of treating, curing or diagnosing. Not therapy.
- No TIPP cold-water or intense-exercise steps; no ice or cold-water imagery; no pain or shock coping suggestions.
- Do not present VITALS or SMART as DBT skills.
- No crisis, self-harm or suicide imagery as a hook. Include the 988 line (US) whenever the topic is about hard moments, urges or distress, and keep it on the CTA slide footnote every time.
- Radical Acceptance never means tolerating a harmful situation. Comparisons (ACCEPTS) is for perspective, never "you shouldn't feel this".
- No shame, "fix your emotions" hype, or before/after claims. No eating-disorder specifics, numbers, weights or calories.
- Research claims must be modest and sourced. Anything attributed to a person (Linehan etc.) must actually be theirs. Never credit our own wording to someone else. Our own example phrases are labelled as examples, not quotes.
- Fonts, colors and layout may change; these rules may not.

## 5. Posting through Zernio
- Zernio MCP connector, TikTok account `mymindiswiseaf`, account id `6b1207e83e4c24b4cccfae58` (Business-app connection suggested by publish id).
- Slide PNGs are committed to the public repo `dariadobrolinski/wisemind-carosuel-ads` under `carousels/<date>-<slug>/slide_NN.png`; use the raw.githubusercontent.com URLs. Zernio's `validate_media` / `validate_post` fetch them fine.
- The simple `posts_create` tool has no TikTok settings. Use `call_tool` with name `posts_create_post`, with `tiktok_settings`: privacyLevel PUBLIC_TO_EVERYONE, allowComment true, mediaType photo, photoCoverIndex 0, autoAddMusic true (Daria wants auto music; TikTok suggests chill instrumentals on her account), contentPreviewConfirmed true, expressConsentGiven true, description = full caption with the 5 hashtags. `content` = the title (90 chars max, hashtags are stripped).
- Approval: as of 2026-12-03 Daria turned OFF manual approval. Daily runs schedule the post with `scheduled_for` and `timezone` (no `requires_approval`, no `publish_now`) after all checks pass, so it goes live at the slot time unless Daria deletes it first. TikTok posts cannot be unpublished through the API; Daria deletes in TikTok.
- Posts show status `publishing` for several minutes before going live. Re-check with `posts_get`.
- Test posts: use privacyLevel SELF_ONLY.

## 6. Output format (spec JSON, see states-example.json)
{ "title": "...", "description": "...caption with 5 hashtags...", "slides": [ {"type":"hook","bg":"dawn","head_size":108,"headline":"Your heart says *panic.* Your head says *it's* *fine.*","sub":"..."}, {"type":"split","top":{name,tag,desc,quote},"bottom":{...}}, {"type":"venn","heading":"...","sub":"..."}, {"type":"cta","heading":"Find your *Wise Mind*","text":"...","footnote":"..."} ] }
Render: python3 make_carousel.py spec.json out_dir logo.png "Lexend[wght].ttf" cta.png
Code checks before posting: title <=90, exactly 5 hashtags, <=1 emoji, <=4 slides, 4:3 PNGs, banned words (free, cure, treat, heal as whole words; "text" only inside "call or text 988"), no "ice"/"cold water", 988 line present, no topic repeat.

## 7. What carousels are for (giveaway line)
Educational AND a reason to download. Fair game: skill names, what each is for, when to use which, what emotions are telling you, myth-busts, modest cited science, relatable scenes (not texting), "signs you're in Emotion Mind / Wise Mind", saveable cheat sheets and flow charts that name skills without teaching them. Teaser only: steps, full acronym breakdowns, exercises, takeaways, lesson cards.
Best performer so far (per Daria): the saveable DBT cheat sheet, and the flow chart post. Prefer dense, saveable, simple-short-item formats when a topic fits, still within 4 slides.

Content pillars (2 per day): 1 when to use which skill; 2 what your emotions are telling you; 3 myth-busts; 4 relatable scenes and signs of Emotion/Reasonable/Wise Mind; 5 saveable cheat sheets and flow charts (names and purposes only); 6 the science, modest and cited.

## 8. Research gate (nothing posts without it)
1. Topics come from a vetted bank (`topic-bank/` in the repo): each topic has fact sheets (claim, source title and URL, what the source says, confidence), approved once by Daria. The daily run uses only approved claims and does not research live or chase trends.
2. Every slide traces to a claim in the fact sheet. Prefer Linehan's manual, peer-reviewed work, NIH/NIMH/APA and similar.
3. An independent check (fresh context) verifies each claim, flags overreach, giveaways, safety issues, misattribution, texting scenarios, thin slides.
4. Code checks from section 6.
5. Human approval was turned off by Daria on 2026-12-03. Steps 1-4 are therefore the only gate: if any check fails or a problem cannot be fixed, do not post, and push-notify Daria. Daria can still delete a scheduled post in Zernio before it goes live.

## 9. Posted log (do not repeat)
- 2026-12-03: "Your mind wanders almost half the day" (topic 09, mind-wandering study).
- 2026-12-03: "The 3 states of mind in DBT" (Emotion Mind / Reasonable Mind / Wise Mind). First post went public and Daria deleted it so the music could be redone; the v3 version is the approved style.
- Earlier carousels in other chats (from Daria's history): saveable DBT cheat sheet, flow chart, radical acceptance, STOP, TIPP. Check with Daria or her TikTok before reusing those topics.

## 10. UI manifest (TODO)
Needs real app screenshots; the four JPEGs in the project are personal photos, not app screens. Until then carousels are text and brand only and must not describe UI beyond APP_LAYOUT.md.


## 11. Specificity rule (added 2026-12-03, Daria: "not generic, actually helpful")
Every carousel must teach the viewer something specific they did not already know, drawn from the topic file:
- Slide 2 (and 3 if used) must contain at least one concrete specific: a number, a named study with its design (who, how many, what was compared), a surprising finding, or a precise distinction. Generic advice ("be kind to yourself", "take a breath", "it's okay to feel") is not enough on its own.
- State the finding in plain words with the honest size and limit ("one small study", "effects were modest", "30 people") instead of hype. Specific and modest beats vague and bold.
- Give the viewer one takeaway they can use today that is NOT a skill step or exercise: a reframe, a pattern to recognise, or a myth they can drop. Keep skill steps, acronyms, exercises and takeaway lines in the app.
- Check the topic's "App overlap" and its "Don't say" list; if overlap is HIGH, use only the myth-bust or research angle.
- Keep the 988 line and the "skill practice, not therapy" line. Never present research as proof that WiseMind helps or treats any condition.
- The independent reviewer must also flag any slide that is generic (could appear in any wellness post) and send it back for a concrete specific.


## 12. What the performance data says (maintained by the daily performance review)
Source: carousel-system/PERFORMANCE.md. Read this before picking a topic, hook or slide types. These are soft preferences learned from Daria's own account. They never override sections 0 and 4 (Daria's rules, safety, accuracy), and a pattern needs at least 3 mature posts per group before it is written here.
- Status 2026-12-31 (no supported pattern; soft leans only, all LOW confidence): 35 mature posts (median 176 views, standout bar ~525). The 12-28 pair matured high (worry predictions 752, thanks vs sorry 560) and hangry (12-29 7 PM, still provisional) is at 798 with 13.2% completion and 4 saves. But the other three recent posts stayed low: positive self-statements 65, good news 105, bedtime writing 173 (all provisional). So 3 of the last 6 posts were high and reach is NOT steadily recovered. The three high ones lead with a concrete, checkable figure or a relatable everyday moment (91.4% of worries, thank vs sorry, hunger and mood) and reach 9.6-13.2% completion; the low ones are either negative-framed (self-statements) or ask an abstract 'does it matter / can it help' question (good news, bedtime), completion 4.2-9.3%. That is 3 vs 3, provisional, and slot, layout and theme vary, so it is a thing to watch, not a rule. Soft lean for now: open on the everyday moment or the figure itself (a recognisable situation or a percentage) rather than an abstract 'can X help Y?' question. Do not change the recipe. Default behaviour stays as in sections 0-11. Recheck once 12-29/12-30 posts are mature (12-31 to 01-01).
- Reach drop continues (MEDIUM confidence it is not a content-style effect): the 12 mature posts that aired 12-14 to 12-22 have a median of 112.5 views against 403 for the 20 mature posts before (8 of 16 pipeline posts before 12-14 reached 700+, none since). It spans every topic, pillar, slot, theme and layout, so treat it as distribution (cause unknown), not a verdict on any style. Do not change the recipe because of it. Daria may want to check TikTok account status/Content check in the app. Posts were also lost: nothing aired on 12-16, 12-19, 12-23 or 12-24 (both slots), and only one post on 12-18, 12-22 and 12-25 (12-26 and 12-27 also had none). Posting every day matters more than any style choice right now (12-28 was the first two-post day since 12-21).
- Slot (LOW, 2026-12-31, pipeline posts only): 1 PM (n=17, median 264 views) vs 7 PM (n=15, median 175): medians moved with the two 12-28 posts and the ranges overlap heavily (1 PM 752 and 65 in the same week, 7 PM 560 and 798), so no supported difference. Keep both slots.
- Slide types (LOW, 2026-12-31): stat slide (n=18, median 134 views) vs none (n=14, median 217): no supported difference (high posts appear with and without a stat slide: worry 752 with, thanks vs sorry 560 without), so pick the layout the topic needs. hook-split-points-cta vs hook-points-points-cta is worth watching, but topic is confounded.
- Hook style and pillar: no supported difference (reassurance/myth-bust vs other alike; emotions/science ranges overlap, other pillars under 3 posts).
- Saves and completion (anecdotal, n too small to rank): most saves from own-name self-talk 10, cheat sheet 9, procrastination 8, liking gap 6, naming feelings 5 (a 'try this wording' idea, a 'which one is this?' sorter, a named study, a relatable everyday reframe). Completion: liking gap 22%, cheat sheet and own-name 15%; lowest breathing 1.1%, hiding 2.6%, conversation forecast 3.5%.
- Caption questions: 0 comments on every measured pipeline post, so styles cannot be compared. Data caveats: 12-05 pair returns no analytics; the non-pipeline video of 12-08 is excluded.

## 13. Look variety (added 2026-12-13, Daria: "switch up the gradients so they're not all the same, switch up the UI once in a while")
The renderer now supports a spec-level `"theme"` and `"flip"`, plus a hook `"layout"`. Same warm brand palette and same rules (no boxes, no counters, no top labels, App Store screenshot last); only the composition changes.
- `"theme"`: classic (the old look), sunrise, rose, lilac, peach, dusk, mist. Sets the gradient for every slide kind so one post stays cohesive.
- `"flip": true` mirrors the gradient left to right (doubles the variety).
- Hook slide `"layout": "left"` gives a left-aligned headline; omit for the centered default.
- Per-slide `"bg"` still overrides the theme when needed.
- Rotation rule for daily runs: read the `theme`, `flip` and hook `layout` of the last 3 carousels in `carousels/*/spec.json` (older specs without a theme count as classic). Pick a theme that is NOT one of those 3, alternate `flip`, and use `"layout": "left"` on roughly every third post. Record the choice in the spec.
- Still check legibility on the contact sheet (charcoal text must read clearly on every bloom) and re-measure vertical centering as usual. Specs without a theme render exactly as before.
