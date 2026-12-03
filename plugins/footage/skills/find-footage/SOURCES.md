# Allowed footage sources

Search these with Claude in Chrome. The licence shown on each clip's own page is the one that counts: check it every time, because some sites mix licences. `footage.py` accepts only the site and licence names in the tables below.

## Free stock video (no credit required, credit is still kept in CREDITS.txt)
| `--site` | Search link (replace QUERY) | `--licence` | Notes |
|---|---|---|---|
| pexels | https://www.pexels.com/search/videos/QUERY/ | pexels | Free for commercial use. Do not sell the clip on its own unchanged; no suggestion that people in it endorse the product. |
| pixabay | https://pixabay.com/videos/search/QUERY/ | pixabay | Same idea as Pexels. Skip clips with recognisable brands or logos. |
| mixkit | https://mixkit.co/free-stock-video/QUERY/ | mixkit | Use the free stock video licence only (not the "restricted" items). |
| coverr | https://coverr.co/s?q=QUERY | coverr | Free clips only. |

## Open archives (credit usually required)
| `--site` | Search link | `--licence` | Notes |
|---|---|---|---|
| wikimedia | https://commons.wikimedia.org/w/index.php?search=QUERY&title=Special:MediaSearch&type=video | cc0, cc-by, cc-by-sa, public-domain | Licence and author are on each file page. CC BY and CC BY-SA must be credited. Also has official sport footage, e.g. Real Madrid's own videos (CC BY): use `footage.py wm-search` / `wm-get`. Good for places in Laos (search "Laos", "Vientiane", "Luang Prabang", "Mekong"). |
| archive | https://archive.org/search?query=QUERY&and%5B%5D=mediatype%3A%22movies%22 | public-domain, cc0, cc-by, cc-by-sa | Only items whose page clearly says public domain or a CC licence. Many uploads are not the uploader's to give: when in doubt, skip. |
| nasa | https://images.nasa.gov/search?q=QUERY&media=video | public-domain | Space and Earth footage. Do not use the NASA logo or suggest NASA endorses anything. |
| esa | https://www.esa.int/ESA_Multimedia/Search?SearchText=QUERY | cc-by-sa | Only items marked CC BY-SA 3.0 IGO. Credit "ESA". |

## Person's own or permitted footage
| `--site` | `--licence` | Notes |
|---|---|---|
| own | own | Footage the person filmed or owns. Ask them to confirm. |
| permission | permission | Footage they have written permission to use (for example from a partner company). Put who gave it in `--author` and the note in `--note`. |
| youtube | cc-by | Use `footage.py yt-search` / `yt-get`: only videos marked "Creative Commons Attribution licence (reuse allowed)" from verified channels, or the person's own channel (`--own`). Standard-licence videos are links only. |

## Not allowed
Any site not listed above; Google image or video search results (they are not a licence); social-media posts; film, TV, news or music-video clips; stock-site preview files with watermarks; CC NonCommercial (NC) or NoDerivatives (ND) licences (edits and paid use are not allowed); "free" clips whose page shows no licence; anything behind a login or paywall.

## Search tips
- Search in English on the stock sites. Add the place ("Laos", "Thailand", "Asia") when the story is local; many sites have little Lao footage, so wider Southeast Asia scenes (rice fields, rivers, markets, temples without Buddha close-ups) often fit.
- Filter for orientation on the site when the video is 9:16.
- Pexels and Pixabay offer several sizes: take 1080p (or 4K only if the edit is 4K).
