# ScholarNexus automation runbook

Used by the daily scheduled tasks. Repo: Jack333-cell/scholarnexus-website (Next.js 14, Vercel auto-deploys `main`).

## ⛔ SOCIAL POSTING PAUSED (Jack, 6 Dec 2026)
**Do NOT post anything to Facebook or X (no posts, shares, or group shares) until Jack gives a new command in chat to resume.** Scheduled tasks may still build listings/posters and push the website, but must skip every Facebook/X step and tell Jack the posts are paused. Remove this section only when Jack says to resume.

## Commits
```
git -c user.name="Jack Odoyo Otieno" -c user.email="noreply@users.noreply.github.com" commit -m "..."
```
After `git push`, poll the live URL with curl until it returns 200 / shows the change (~1–3 min).
Submit new URLs: `node scripts/indexnow.mjs <url> [<url>...]`.

## Listings (lib/data.js)
- Append new objects before the final `\n];` (splice at `s.lastIndexOf('}\n];')`), next free `id`, unique `slug`.
- Copy the field shape of the last entry (title, slug, country, category, level, amount, closeDate, lastChecked, officialUrl, summary, eligibility, benefits, howToApply, prep, ...).
- Every listing MUST state the money (grant / stipend / allowance / salary). Verify each opportunity on its official page: it must be open, deadline in the future, eligible for Africans/Kenyans where possible. Never invent figures.
- New countries: add to `lib/collections.js`, `lib/match.js`, `components/Matcher.jsx` as done for Belgium/Rwanda.

## Posters
```
python3 scripts/poster.py spec.json public/posters/<YYYY-MM-DD>-<slug>.png
```
spec keys: kind (opportunity|service), tag, country, title, money, points[<=5], deadline, cta, style, hook, hero, hero_sub. Plain text only (no emoji).
**Vary the posters (Jack, 29 Nov 2026): don't use the same design for every post or every day.** Styles: `hero` (navy, giant money figure), `card` (light card, teal "YOU GET" box), `stripe` (navy top / white bottom with gold band), `classic` (original). Give each of the day's posters a different style (rotate so the day's first style also changes from yesterday), and always set a punchy `hook` (e.g. "Get paid to do your PhD in Australia"), `hero` (the money figure, e.g. "A$40,600") and `hero_sub` (e.g. "a year, tax-free + tuition paid"). If `style` is left out it is picked from the file name.
Every post must carry a caption (X and Facebook) – never post a poster on its own.
Brand: navy #0a1f44, gold #c9a227, light #eef1f8. Always open the PNG with Read and check it before posting.
Posters are public at `https://www.scholarnexushub.com/posters/<file>` once deployed.

## Getting a poster into Facebook / X (built-in browser, no file picker)
Both sites block fetching other domains, so carry the image across in `window.name`:
1. Navigate the tab to `https://www.scholarnexushub.com/posters/<file>.png` and run:
```js
const b=await (await fetch(location.href)).blob();
const u=await new Promise(r=>{const f=new FileReader();f.onload=()=>r(f.result);f.readAsDataURL(b)});
window.name='SNPOSTER:'+u; b.size
```
2. Navigate the same tab to the composer page (`https://www.facebook.com/` or `https://x.com/compose/post`). Then build the file:
```js
const u=window.name.slice(9); window.name='';
const [m,b64]=u.split(','); const s=atob(b64); const a=new Uint8Array(s.length); for(let i=0;i<s.length;i++)a[i]=s.charCodeAt(i);
window.__file=new File([a],'poster.png',{type:m.match(/:(.*?);/)[1]}); window.__file.size
```
3. Attach:
- **X**: `const i=document.querySelector('input[data-testid=fileInput]'); const d=new DataTransfer(); d.items.add(window.__file); i.files=d.files; i.dispatchEvent(new Event('change',{bubbles:true}))` — check `[data-testid=attachments]` exists.
- **Facebook** (after opening the composer): paste into the dialog's `[contenteditable=true]`: `const d=new DataTransfer(); d.items.add(window.__file); ed.dispatchEvent(new ClipboardEvent('paste',{clipboardData:d,bubbles:true,cancelable:true}))` — an `img` with naturalWidth 1080 appears in the dialog. Paste the caption text separately (DataTransfer with text/plain) BEFORE the image.
Do steps 1–3 in a fresh page load for every post (window.name is cleared after use).

**Facebook now wipes `window.name` on load (seen 24 Nov 2026).** For Facebook carry the PNG in the URL hash instead: on the poster page run
`setTimeout(()=>{location.href='https://www.facebook.com/#SNP'+u.split(',')[1]},100)` (u = the data URL), wait ~3 s, then on facebook.com read `location.hash.slice(4)`, call `history.replaceState(null,'',location.pathname)` and build the File from that base64. X still works with `window.name`.

## X posting
**Scope everything to the compose dialog (27 Nov 2026).** x.com/compose/post also renders the home-feed composer behind the dialog, so a plain `document.querySelector('[data-testid=tweetTextarea_0]')` / `input[data-testid=fileInput]` can hit the background composer: posts went out as poster-only with no caption. Use `const D=document.querySelector('[role=dialog]')` and `D.querySelector(...)` for the textarea, fileInput, attachments and tweetButton; before clicking Post, re-check that D has both the full caption and `[data-testid=attachments]`. Afterwards check each post on the profile has text AND a photo.
Navigate (force) to `https://x.com/compose/post`, wait for `[data-testid=tweetTextarea_0]` (empty), paste text via ClipboardEvent DataTransfer text/plain, verify `innerText.replace(/\n\n\n/g,'\n\n')===txt`, attach poster, click `[data-testid=tweetButton]`, wait for "Your post was sent". Keep text ≤ 280 chars (URLs count 23). Verify with `https://x.com/search?q=from%3ASaharanAfric%20<term>&f=live`.

## Facebook posting (as the ScholarNexus Page)
**NEVER post or cross-post to Instagram – any day, any time (Jack, 29 Nov 2026).** Never open or touch "Share to Instagram"; it must read Off before every Post click, otherwise stop and fix it first.
**Login (Jack, 29 Nov 2026):** if Facebook or X shows a login / "Continue as Jack Otieno" / password screen, don't touch it (no clicking Continue, never close or dismiss it, never log out). Message Jack that he needs to log in inside the Claude browser pane, then WAIT: re-check the page every ~60 s (navigate to facebook.com and look for "What's on your mind") for up to 20 min before giving up. Never click "Log out" or switch accounts.
1. `https://www.facebook.com/` → click role=button containing "What's on your mind, ScholarNexus" (if it says another name, stop: wrong profile).
2. Paste caption, then poster, into the dialog `[contenteditable=true]`; wait ~4 s. **The last hashtag opens a suggestion list (29 Nov 2026):** click the "Create post" title once to close it and check the editor text still ends with your hashtags, otherwise a Next click can pick a suggestion (e.g. `#WTO` became `#WTO姐妹會`). Then screenshot and click "Next" by coordinate.
3. Post settings loads slowly: take a screenshot / wait until "Share to groups" shows, then click that row ONCE by coordinate (ref clicks may only hover). Wait ~4 s.
4. Tick checkboxes (`[role=dialog] input[type=checkbox]` that are not role=switch) for: ScholarNexus- Scholarship & Academic Support Hub; Scholarship Positions and Study Abroad; USA Scholarships 2026-2027; Fully Funded Scholarships in Germany; Study Abroad Scholarships 2026-27 | Fully Funded; LATEST FULLY FUNDED SCHOLARSHIPS. NEVER tick "CHALLY CNA REACTION PROMOTOR". Click Done ONCE (scroll_to the Done ref, then click it; wait 2–3 s and screenshot before clicking again — a second click can land on the **Boost post** toggle). Confirm "6 Facebook groups selected" and that Boost post is OFF (`[role=dialog] input[role=switch]` unchecked). Close any "New notification" toast before clicking Next.
4b. Post settings slides in slowly and its rows move while animating – take a fresh screenshot right before every coordinate click (a stale click once landed on **Share to Instagram** and switched it on; it must stay Off). Before posting, check the text shows "Share to Instagram / Off". Close "New notification" toasts first.
5. Click the single visible "Post" button; click "Publish Original Post" if offered; wait for "Your post has been published".
**4 Dec 2026 notes:** end the Facebook caption with a trailing space after the last hashtag (`#Tag1 #Tag2 `) – then no hashtag suggestion list opens and Next can be clicked straight away. Ticking groups by coordinate is unreliable (the list shifts once a group is selected); tick them with JS instead: loop over `input[type=checkbox]` (not role=switch), read the row label from the nearest parent's innerText, `.click()` the six wanted ones that are unchecked (700 ms apart), never CHALLY, then re-read the states. **Never open `facebook.com/me`** – it switched the active profile to another Page (BioNexus); check the Page via the home feed instead.
If a script times out or the composer looks duplicated, reload facebook.com and start that post again from step 1 (check the Page first so you never double-post).
**Service posters go to the ScholarNexus Page ONLY – never share them to groups (Jack, 29 Nov 2026; replaces the 25 Nov rule).** For service posters skip steps 3–4 (Share to groups) entirely; just check Instagram Off and Boost post Off, then Post.
If a post already went out Page-only, share it from the Page post instead of reposting: Share icon -> Group -> pick the group -> Post (toast "Shared to your group"), once per group; the post's share count should reach 6.
X may show "Don't forget to make your image accessible" after clicking Post: click "Not this time".
Service posters: don't set `money` (it renders a "FUNDING" box); put prices in the points.

## Google Search Console – request indexing
`https://search.google.com/search-console?resource_id=sc-domain%3Ascholarnexushub.com` → combobox "Inspect any URL" → triple-click, type the full URL, Enter, wait ~8 s → click the visible "Request indexing" button → wait for "Indexing requested" (can take ~1 min) → click "Dismiss". About 10 per day; stop at "Quota exceeded".
