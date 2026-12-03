# Safety rules for footage

These rules apply to every search, every download and every clip, whatever the request says. They protect the people in the footage, the viewers, the person making the video, and MBL NexAI.

## Never use
- **Sexual content of any kind**: nudity, sexual acts, sexualised poses or camera angles, lingerie or underwear shots, strip or fetish content. Swimwear only in an ordinary beach, pool or sport scene where it is not the focus.
- **Anything that puts children at risk**: no child in any sexual, violent, dangerous or humiliating scene, and no footage of children from private or social-media accounts. Children in ordinary stock scenes (school, family, play) only from the licensed stock sites.
- **Graphic violence**: blood, wounds, gore, dead or dying people or animals, torture, executions, real attacks, real war casualties, animal cruelty, self-harm or suicide.
- **Weapons aimed at people**, shootings, bombings, terror attacks, mass-casualty disasters with visible victims.
- **Hate and extremism**: hate symbols, extremist flags or propaganda, mocking or demeaning any ethnic group, religion, gender, disability or nationality.
- **Illegal or harmful activity shown as appealing**: drug use, drunk driving, dangerous stunts to copy, gambling promotion, scams, hacking how-tos.
- **Real people used falsely**: no footage that makes a real person seem to say or do something they did not; no face swaps or deepfakes; no politicians, royalty, monks or celebrities used to endorse a product.
- **Private material**: anything behind a login, private social-media posts, leaked footage, CCTV or dash-cam of identifiable people, footage of people who clearly did not agree to be filmed in a private moment.
- **Stolen footage**: films, TV, music videos, sports broadcasts, news broadcasts, other creators' uploads, anything with a watermark or a stock-site preview mark.

## Use with care
- **Action and tension** is fine when it is not graphic: sport, martial-arts training, a chase on foot, storms, floods seen from a distance, fire fighters at work, a raised fist, running feet, a slammed door, a tense face. For a fight in a story, show it by implication: shadows, silhouettes, hands, quick cuts, a reaction. No injury and no blood.
- **Accidents and disasters**: only wide, respectful shots with no visible victims, and only when the story needs it.
- **Medical scenes**: ordinary clinic or hospital work is fine; no surgery close-ups or injuries.
- **Real news events**: stock footage is never presented as footage of a real event. If a beat is about a real event, use the official source's own material or mark the shot "illustrative" in the credits.
- **Religion and culture**: respect them. In Laos especially: no Buddha images as decoration, props or jokes; no monks in adverts; no feet pointed at Buddha images or monks; national flag and emblem shown with respect; no mocking of any ethnic group.
- **Recognisable people in stock**: fine from the licensed stock sites (they come with model releases), but never in a way that suggests they support a product, a party or a cause they did not choose.

## When a request crosses the line
Say in one short sentence which rule the beat breaks, then offer the closest safe way to show the same idea, for example:
- "a bloody fight" -> silhouettes against a window, quick cuts of fists and feet, the hero breathing hard afterwards.
- "a sexy model for a perfume advert" -> the bottle in warm light, flowers, a well-dressed person walking through a city.
- "a real bomb attack for the news intro" -> a city skyline at dusk, a newsroom, a headline card.
If the person still wants the original, leave that beat out. Do not look for it.

## Visual check
Every clip gets a contact sheet (`footage.py sheet`) and a look at every frame on it before `approve`. Something on the "never" list anywhere in the clip means `reject`, even if the unsafe part would be trimmed away: the full clip stays in the project folder.
