# UFO 1952 re-edit v2: part 2 (s05 to s09) for the channel manager's check

Files:
- `ufo_v2_part2.mp4`: part 2 alone (s05 to s09, 2:56; in the full film it runs 2:32 to 5:28).
- `ufo_v2_0000-0528.mp4`: 0:00 to 5:28 in one piece. Part 1 now carries the radar camera retrofit; part 2 follows.
- `part2_frames.jpg`: a frame every 2.5 s across part 2.
- All at -14 LUFS. Nothing uploaded.

Scenes: s05 the lights · s06 no staff car · s07 one week later · s08 the chase · s08b Langley · s09 the President calls. Part 3 (s10 press conference onward) is next.

## The three weak spots from part 1
1. **Real documents.**
   - Evening Star, Washington, 28 July 1952, the inside page "Experts Study 'Objects' Seen In Skies Again" (Library of Congress, Chronicling America, public domain).
   - Each highlight comes from the page's own OCR word coordinates (ALTO), so the amber sweep sits exactly on the printed line the narrator is saying. No recreation; the page is the LOC scan.
   - Lines used:
     - "For the second Saturday ... radarscopes picked up as many as a dozen" (s07)
     - "F-94 jets of the 142nd" (s07)
     - "First Lt. William L. Patterson reported seeing two or three lights" (s08)
     - "The Air Force definitely does not know what the objects are" (s09)
   - Also the real NARA memo of 26 July 1952:
     - "On 21 July 1952, Col D. L. Bower and Capt E. J. Ruppelt went to..." (s06: Ruppelt in Washington that Monday)
     - "he received a call from Mr. Al Chop from the PIO" (s07)
     - item 7, "the President had requested Gen Landry to find out the details of the sighting" (s09; the memo's own underline and "Note!" are on the page)
   - Tool: `build/newspaper.py` (any LOC page + phrase in, region image + exact highlight boxes out).
   - Front pages: 29 and 30 July 1952 carry the story too ("Those Flying Things May Prove To Be Only Weather Balloons"; "Pentagon Says 'Saucers' Are Natural Phenomena Caused by Inversion"). They are kept for s10/s11 in part 3.
2. **Radar camera.** Every scope shot now has one deliberate move:
   - push on a blip
   - pull back to the whole city
   - lock-on brackets that hold or break (the s05 blip that blinks out, the Langley lock that breaks, the 7,000 mph target)
   - Retrofitted in part 1: the s01 pull from the cluster to the city, the s01 push and lock on one blip, the s04 pull to the 20-mile picture, the push to the seven, the tracked drift, the fast pull as two streak off, and the lock before the 7,000 mph jump.
3. **Sound.** Every effect kind is exactly one file (`assets/audio/sfx_v2/<kind>.wav`, or `sfx/`): ping, ping_low, rustle, page, jet, tick, shutter, key, whoosh, hit, sting, plus new static (radio) and ring (telephone). Replace one file and that sound changes everywhere. Still synthesized.

## Deviations, and why
- **s07.1 time**: Ruppelt says targets came back "about 10:30 P.M."; the Evening Star of 28 July says 9:08 p.m. The two sources disagree, so the line no longer gives a time: "Saturday night, July 26. Almost exactly a week later."
- **s08.3b Al Chop** is added and verified in several accounts of Chop's recollection (e.g. the Wikipedia article on the 1952 incident, NICAP). I could not confirm the year 2001, so on screen it reads "as Al Chop later recalled it", with no year.
- **s08.3c** ("the instant the planes appeared, the targets disappeared") is **not** used: no source on hand.
- **s06**: no Evening Star page from 21 or 22 July carries the story (pages 1 to 8 of the 21st and 1 to 5 of the 22nd were searched). So "from a newspaper at the airport" plays over Ruppelt's photo and reporters at the Washington MATS terminal (1951 film), and nothing pretends to be the paper he read.
- **s05 pilot**: the quote is Ruppelt's text; the pilot is unnamed (no source for "Pierman").
- **Quotes on screen** match Ruppelt word for word. The narration line in s06 is a paraphrase; the on-screen quote is exact: "...if saucers were buzzing Pennsylvania Avenue in formation I couldn't care less."
- **Cards on black**: two new time cards ("July 26, 1952 · Saturday night", "July 28, 1952 · 10:00 a.m."), six in all so far. The 5:00 and 5:01 times sit on archive film, not black.
- **Maps**: the regional maps (New Castle, Langley) use real positions and a simplified shoreline, labelled as such.

## Three places part 2 is still weaker than the bar
1. **Faces**: there is no photo of Nugent, Barnes, Patterson or Chop that I can license, so people appear only through their words and the rooms (1958 ATC photo, 1951 MATS terminal film). A licensed photo of Patterson or Chop would lift s07/s08.
2. **Night**: almost all 1952 film is daylight, so the night beats are code-built skies (labelled). Real night footage of Washington or of an airfield from the period would beat them.
3. **Sound** is still synthesized (static, ring, jet). The swap is now one file per kind whenever human-recorded files are available.
