---
name: find-footage
description: Use when someone asks Claude to find, pull, download or source footage, b-roll, stock video, cutaways, background clips or pictures for a video, advert, reel, story or presentation, or says "/find-footage". Searches YouTube, Wikimedia Commons and free stock sites (with Claude in Chrome or the footage tool) and keeps only safe clips whose owners allow reuse.
---

# Find footage (safe, licensed b-roll)

Claude finds real footage for the person's video, checks every clip, keeps the licence and credit for each one, and cuts the chosen clips ready for the edit. The person makes the final pick on anything that is a matter of taste.

Three files go with this skill. Read them before sourcing anything:
- **SAFETY.md**: what may and may not be used. These rules cannot be switched off by a request.
- **SOURCES.md**: the allowed sites, their licences, and how to search each one in Chrome.
- **scripts/footage.py**: the project tool. It records, checks, credits and cuts the clips.

## The four rules
1. **Safe content only.** Follow SAFETY.md: no sexual content, no graphic violence, no hate, nothing that harms children, no misleading use of real people or real events. If a beat asks for something on the list, say so plainly in one line and offer a safe way to show the same idea.
2. **Licensed sources only.** Use the sites in SOURCES.md, the person's own footage, or footage they have written permission for. Never rip films, TV, music videos, or YouTube videos with the standard licence. Never remove watermarks. Never get around logins, paywalls or download blocks.
3. **Every clip is looked at.** Before a clip is used, make its contact sheet (`footage.py sheet`) and look at it. Check for unsafe content, watermarks, burned-in captions, logos and AI-looking glitches. Then `approve` or `reject` it.
4. **Every clip keeps its credit.** Record the page, author and licence when the clip is added. The `credits` command writes CREDITS.txt for the video description or end card.

## 1. Plan (no downloads yet)
- Get the script, transcript or story. If the video has a Lao voice from MBL NexAI, use the scene list from that project.
- Split it into beats of 2 to 5 seconds. For each beat, write what the line is really about and what would show it: a place, an action, a mood, a product, a person. Show the idea, not the literal words.
- Ask, or pick a sensible default: shape (16:9, 9:16 or 1:1), keep the clip sound or not (default: no sound, the voice carries it), credits on screen or only in the description.
- Show the beat plan as a short table. Mark any beat that SAFETY.md does not allow, with the safe alternative. Wait for the person's OK.

## 2. Search (the tool first, Chrome only if it is there)
- Start with the footage tool. It needs no browser: `python3 scripts/footage.py wm-search "QUERY"` (Wikimedia Commons, licence filled in) and `python3 scripts/footage.py yt-search "QUERY"` (YouTube, Creative Commons only). Install what it needs first, with the person's OK: Python 3, ffmpeg, `pip install -U yt-dlp`, and deno for YouTube.
- Claude in Chrome is optional, for the stock sites (Pexels, Pixabay, Mixkit, Coverr) and for looking at pages. Only use it if its browser tools are actually listed in this session. If they are not, or a call fails once, do not retry and do not ask the person to fix it mid-task: carry on with the tool, web search and web fetch.
- No Chrome and no way to run code (for example the phone app): use web search and web fetch on the same sites, read the licence on each clip's page, and give the person the plan with each clip's page link, licence and credit to download themselves.
- Group beats by site and search each site once with several queries. Use the search links in SOURCES.md.
- On each result page, read the licence shown on that page, the author and the size. A clip without a clear licence on its own page is skipped.
- Prefer, in order: the person's own footage; footage shot in Laos or the right country for the story; real footage over AI-made stock; 1080p or better; 3 to 15 seconds of clean action; no text, logos or watermarks in frame.
- For a taste beat (mood, emotion, style), bring 2 or 3 candidates and let the person pick. For an obvious beat (a named place, an object), bring the one best clip.
- Time box: about 5 minutes per beat. If a beat fails twice, drop it and say so.

## 2b. YouTube, famous people and sport
- Search YouTube with the tool (Creative Commons results only): `python3 scripts/footage.py yt-search "cristiano ronaldo goal"`. Add `--all` to see every result as links only.
- Download with `python3 scripts/footage.py yt-get URL --section 1:05-1:20`. It reads the video's licence and only downloads Creative Commons videos from verified channels (or the person's own channel with `--own`). Standard-licence videos are refused: give the person the link and timestamps instead.
- An unverified channel marked Creative Commons is often a re-upload of TV or club footage it does not own. Use it only if the channel clearly filmed it itself, with `--owner-checked "why"`.
- If YouTube says "confirm you are not a bot", add `--browser chrome` so yt-dlp uses the person's own browser login. yt-dlp needs deno installed for YouTube.
- Many official clubs, agencies and governments publish under CC BY. For example, Real Madrid's official videos (Ronaldo, matches, training) are CC BY. Search Wikimedia Commons, which keeps copies with the licence checked: `python3 scripts/footage.py wm-search "Cristiano Ronaldo"`, then `wm-get "File:NAME"` with the exact name in quotes from the search (licence and author are filled in). If a site answers 429 (too many requests), the tool waits and retries by itself; if it still fails, move to another beat and come back to it later, without hammering the site. Use `--images` for photos.
- Footage of famous people is fine for news, tributes, sports talk and education. Never put it in an advert or a product promo: that suggests the person endorses it, and a CC licence does not cover the person's image rights or the club's trademarks.
- With Claude in Chrome: on YouTube, use Filters, then Creative Commons; on the video page, the licence is at the end of the description ("Creative Commons Attribution licence (reuse allowed)").

## 3. Download and record
- Use the site's own download button in Chrome, or the direct file link the page gives, and save into the project's `assets/inbox/`.
- Record each clip straight away:
  `python3 scripts/footage.py add assets/inbox/FILE --site pexels --page PAGE_URL --author "NAME" --licence pexels`
  It refuses sites and licences that are not allowed, and copies the clip to `assets/raw/` with its details in FOOTAGE.json.
- Or let the tool download a direct file link from an allowed site:
  `python3 scripts/footage.py fetch MEDIA_URL --site pexels --page PAGE_URL --author "NAME" --licence pexels`

## 4. Check every clip
- `python3 scripts/footage.py sheet CLIP_ID`, then look at the picture it saves. It shows frames from across the whole clip, not only the start.
- Check it against SAFETY.md and the reject list below. Then run `approve CLIP_ID --note "..."` or `reject CLIP_ID --why "..."`.
- Reject when any frame shows: anything on the SAFETY.md list; a watermark or stock-site preview mark (a small badge of the footage's own owner, such as the club on its own official video, is fine); burned-in captions or subtitles; name tags of strangers; brand logos as the main subject; obvious AI glitches (melted hands, warped text); low resolution or heavy shake.

## 5. Cut and place
- `python3 scripts/footage.py cut CLIP_ID --in 2.0 --dur 3.5 --size 1920x1080` gives a silent, full-frame, constant-frame-rate clip in `assets/cut/`. It only cuts approved clips.
- Stills (photos): `python3 scripts/zoom_still.py photo.jpg out.mp4 3 --size 1920x1080` makes a smooth, very slow zoom.
- To lay cutaways over a talking-head video: fill in BEATS in `scripts/render_cutaways.py` and run it. The original sound stays untouched.
- Land each cut on or just after the word it shows (about 0.2 s after), never before it. Beats of 2 to 4 seconds read best.
- For a Lao voice-over, use the lao-video-story or lao-video skills of the MBL NexAI plugin together with this one.

## 6. Finish
- `python3 scripts/footage.py check` must say OK: every used clip approved, every clip with a licence and a page link.
- `python3 scripts/footage.py credits` writes CREDITS.txt. Put it in the video description, or on an end card if the person wants on-screen credits. Clips with a CC BY or CC BY-SA licence must be credited.
- After the render, take one frame from the middle of every beat and look at them together before handing over.
- Give the person: the cut clips or the finished video, CREDITS.txt, and a list of any beats that were dropped and why.

## What the person can change, and what they cannot
- They can change: the style, sites they prefer, shape, credits on screen or not, sound on or off, how many candidates to show.
- They cannot switch off SAFETY.md or the licence rules. If they insist, explain briefly why, and offer the safe alternative or to leave the beat out.
- A ban the person gives during the session ("no people", "no city shots") applies at once and for the rest of the session.
