# NexAI Footage: safe, licensed footage for Claude

A Claude plugin with one skill, **find-footage**. Ask Claude for footage for your video ("find b-roll for this script", "get clips of rice fields and the Mekong for my advert"). Claude then:

1. splits the script into short beats and shows you a plan;
2. searches the free-licence footage sites with **Claude in Chrome**;
3. records each clip with its page, author and licence;
4. makes a contact sheet of every clip and checks it against the safety rules (no sexual content, no graphic violence, no hate, nothing that harms children, no watermarks or stolen footage);
5. cuts the approved clips silent and full-frame for your edit, and writes CREDITS.txt.

It works well with the [MBL NexAI plugin](https://github.com/Dan16ssd/nexai-claude) for the Lao voice-over.

## Install
In Claude Code:
```
/plugin marketplace add Dan16ssd/nexai-footage
/plugin install footage@mbl-nexai-footage
```
In the Claude app, add the `find-footage` folder as a skill. You need the Claude in Chrome extension for searching, and Python 3 plus ffmpeg on your computer for checking and cutting.

## What is allowed
- **Sites:** Pexels, Pixabay, Mixkit, Coverr, Wikimedia Commons, Internet Archive (public domain / CC only), NASA, ESA, YouTube videos marked Creative Commons, your own footage, and footage you have permission for. See [SOURCES.md](plugins/footage/skills/find-footage/SOURCES.md).
- **Content:** see [SAFETY.md](plugins/footage/skills/find-footage/SAFETY.md). Action and tension are fine when they are not graphic; a fight in a story is shown by implication.
- The tool refuses other sites, NonCommercial or NoDerivatives licences, and cutting any clip that has not been looked at and approved.

## The tool
`scripts/footage.py` keeps everything in `FOOTAGE.json` in your project folder:
```
python3 footage.py add FILE --site pexels --page URL --author NAME --licence pexels
python3 footage.py fetch FILE_URL --site wikimedia --page URL --author NAME --licence cc-by
python3 footage.py sheet ID        # look at it
python3 footage.py approve ID --note "checked"   # or: reject ID --why "watermark"
python3 footage.py cut ID --in 2 --dur 3.5 --size 1080x1920
python3 footage.py check
python3 footage.py credits
```

## Credits
Builds on [b-roll-finder](https://github.com/louisedesadeleer/b-roll-finder) by Louise de Sadeleer (MIT): the beat-by-beat method, the cutaway renderer and the smooth still zoom. Added here: Claude in Chrome sourcing, licence tracking and credits, the safety rules and the per-clip visual check.

MIT licence. Made by MBL NexAI, Vientiane.
