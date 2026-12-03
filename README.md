# NexAI Footage: safe, licensed footage for Claude

A Claude plugin with one skill, **find-footage**. Ask Claude for footage for your video ("find b-roll for this script", "get clips of rice fields and the Mekong for my advert"). Claude then:

1. splits the script into short beats and shows you a plan;
2. searches the free-licence footage sites with **Claude in Chrome**;
3. records each clip with its page, author and licence;
4. makes a contact sheet of every clip and checks it against the safety rules (no sexual content, no graphic violence, no hate, nothing that harms children, no watermarks or stolen footage);
5. cuts the approved clips silent and full-frame for your edit, and writes CREDITS.txt.

It works well with the [MBL NexAI plugin](https://github.com/Dan16ssd/nexai-claude) for the Lao voice-over.

## Needs
Python 3, ffmpeg, and for YouTube: `pip install -U yt-dlp` plus [deno](https://deno.com).

## Install
In Claude Code:
```
/plugin marketplace add Dan16ssd/nexai-footage
/plugin install footage@mbl-nexai-footage
```
In the Claude app or claude.ai: download `find-footage.zip` from the [latest release](https://github.com/Dan16ssd/nexai-footage/releases/latest), then in Claude go to Customize, Skills, tap +, Create skill, Upload a skill, and choose the zip (Pro, Max, Team or Enterprise plan, with code execution on). You need the Claude in Chrome extension for searching, and Python 3 plus ffmpeg on your computer for checking and cutting.

### On a phone
1. Open https://github.com/Dan16ssd/nexai-footage/releases/latest in the phone's browser and download `find-footage.zip`. Do not unzip it.
2. Open https://claude.ai in the phone's browser and sign in. In Settings, Capabilities, turn on code execution ("Create and edit files").
3. Go to Customize, Skills, tap +, then Create skill, Upload a skill, and choose the zip. Custom skills need a paid plan (Pro, Max, Team or Enterprise).
4. Open the Claude app. The skill is on your account, so it works there too. Ask, for example: "find footage of the Mekong at sunset for a 30 second advert".

On a phone there is no Claude in Chrome, so Claude searches with web search instead and gives you the plan, the clip links, the licences and the credits. Downloading, checking and cutting the clips need code execution with internet access; if your plan does not allow that, Claude gives you the links to download yourself. For full use (search in Chrome, cut clips), use the Claude desktop app with Claude in Chrome.

## Claude in Chrome is optional
The skill works without it: it searches Wikimedia Commons and YouTube with its own tool. Chrome only adds the stock sites (Pexels, Pixabay, Mixkit, Coverr).
If you want Chrome and Claude says it cannot reach it, check:
1. You use the Claude **desktop app** (Mac or Windows) or Claude Code. The phone app and the claude.ai website cannot control Chrome.
2. The **Claude in Chrome** extension is installed from the Chrome Web Store, and you are logged in there with the same Claude account.
3. Google Chrome is open and the extension is switched on. In Claude Code, start it with `claude --chrome` or type `/chrome`.
4. Your Claude plan includes Claude in Chrome.

## What is allowed
- **Sites:** Pexels, Pixabay, Mixkit, Coverr, Wikimedia Commons, Internet Archive (public domain / CC only), NASA, ESA, YouTube videos marked Creative Commons, your own footage, and footage you have permission for. See [SOURCES.md](plugins/footage/skills/find-footage/SOURCES.md).
- **Content:** see [SAFETY.md](plugins/footage/skills/find-footage/SAFETY.md). Action and tension are fine when they are not graphic; a fight in a story is shown by implication.
- The tool refuses other sites, NonCommercial or NoDerivatives licences, and cutting any clip that has not been looked at and approved.

## The tool
`scripts/footage.py` keeps everything in `FOOTAGE.json` in your project folder:
```
python3 footage.py add FILE --site pexels --page URL --author NAME --licence pexels
python3 footage.py fetch FILE_URL --site wikimedia --page URL --author NAME --licence cc-by
python3 footage.py yt-search "cristiano ronaldo"      # YouTube, Creative Commons only
python3 footage.py yt-get URL --section 1:05-1:20      # checks the licence, then downloads
python3 footage.py wm-search "Cristiano Ronaldo"       # Wikimedia Commons, licence filled in
python3 footage.py wm-get "File:NAME"
python3 footage.py sheet ID        # look at it
python3 footage.py approve ID --note "checked"   # or: reject ID --why "watermark"
python3 footage.py cut ID --in 2 --dur 3.5 --size 1080x1920
python3 footage.py check
python3 footage.py credits
```

## Credits
Builds on [b-roll-finder](https://github.com/louisedesadeleer/b-roll-finder) by Louise de Sadeleer (MIT): the beat-by-beat method, the cutaway renderer and the smooth still zoom. Added here: Claude in Chrome sourcing, licence tracking and credits, the safety rules and the per-clip visual check.

MIT licence. Made by MBL NexAI, Vientiane.
