# UFO 1952 re-edit v2: part 1 (0:00 to 2:32) for the channel manager's check

File: `ufo_v2_part1.mp4` (1920x1080, 30 fps, 2:32, -14 LUFS). Not uploaded anywhere. Build: `build/gen_v2.py s01 s02 s03 s04` + `build/scenes_v2.py`, `build/build_audio_v2.py`.

Part 1 is s01 to s04 (cold open, the release, the summer, 11:40 p.m.). It runs 2:32 instead of 2:20 because the new s01.2 and s01.3 lines and the opening 1952 bite are longer than the v1 lines.

## What is in it
- About 45 cuts in 152 s (v1 had 9 in the same stretch). Hard cuts only, no colour wipes, global 16 mm grain.
- **Real 1952 voice at 0:00**: Samford, "...credible observers. Of relatively incredible things." (AU1, DVIDS PR171, 03:06 to 03:12), with a lower-third and a waveform drawn from the recording. The 2-second pause between "observers" and "of" is shortened to 0.45 s with the same room tone; no words changed. No music under it.
- **Archive film** at native speed: White House, Pennsylvania Avenue, streetcar with the Capitol, airport (The Nation's Capital 1947, NARA CC0); Pentagon office, May 1952 (NARA PD); Korea 1952 (Universal-International News; Army film); B-47 refuelling 1951; airliner and airport 1953 (Flying with Arthur Godfrey); 51st FIW technician (1952).
- **Real documents**:
  - NARA memo for record, 26 July 1952, Blue Book trip to Washington (NAID 596293). The date is highlighted, and so is the line "recent sighting by radar over Washington Municipal Airport on Saturday night".
  - Haines 1997 CIA study, page 2: "midsummer madness" is highlighted on the real page.
- **The real 1951 USGS Washington West sheet**, with blips over the White House and the red restricted box over the White House and Capitol (labelled RECONSTRUCTION). A vector map from real coordinates covers National, the Pentagon and Andrews, which the 1951 sheet does not reach.
- T3 radar in #39FF7A on #050A07, with the Reconstruction tag bottom-left on every scope.
- Cards on black in part 1: "The weather.", "Unresolved.", "July 19, 1952 · 11:40 p.m." and the title. The release date, the book and the 7,000 mph readout are overlays, not cards.

## Deviations from the brief, and why
- **Transcripts**: WhisperX can't run here (its model hosts are blocked). I used the DVIDS closed-caption files instead (machine captions, "not reviewed") plus forced alignment. Details: `research/audio-1952-transcript.md`.
- **s01.6b (Ruppelt's own voice) is cut**, per the brief's fallback: AU4 has no caption file and no line can be verified word for word.
- **The Ramey bite (s10.5b) is in AU2 at 28:22, not AU3.** A reporter asks about scrambling fighters over the District; Samford hands it to Ramey.
- **Names**:
  - Cocklin and Pierman are not named: no source on hand names them.
  - Harry Barnes is named as supervisor. Single source (CNN photo caption) plus Ruppelt's "senior controller", so body text only, never a hook or title.
  - The Holcomb line follows Ruppelt: "was not convinced these were weather targets". The "too weak inversion" wording isn't in my sources.
- **s07 (Chop)**: Ruppelt says the reporters "were asked to leave", not that Chop asked them. The line now says Chop was in the room and the reporters were asked to leave.
- **Sources not used**:
  - F7: just Bradley at a lectern, and no license on the page.
  - F25: Prelinger, no license stated.
  - F3 is the 51st FIW in Korea flying F-86s, so it is never shown as an F-94; F-94s are the real F-94 photos.
  - F19: no usable light-in-the-sky shot found; the night-sky light is code-built and labelled.
- **Documents**: D2 (Commons returned 429), D4 (the CIA page moved) and D5 (war.gov returns 403) were not reachable. Per the brief: D1 and Haines are used, and nothing claims which release file is on screen. File IDs in the list are the real ones from DVIDS and the brief.
- **Sound**: Freesound, Openverse and Soundza are not reachable or need a key, so effects are synthesized, the same file per kind every time.
- **LEMMiNO reference frames**: youtube.com is not reachable here, so no frames were pulled. The comparison below is against the brief's description.

## Three places ours is weaker than the bar, and the fix for each
1. **Sound texture**: synthesized ping, paper and jet sound thinner than human-recorded drones. Fix: give me a Freesound/Openverse route, or drop CC0 files into the repo; the builder swaps them in one line each.
2. **Documents on screen**: part 1 has two real documents, and the bar leans harder on them. Fix: the Evening Star front pages (LOC tiles reachable) for s03/s05/s06/s10, and D2/D4 when Commons and the CIA respond.
3. **Radar camera**: the scopes push in slowly, but the bar's diagrams move with more intent (a pull back to reveal scale, a lock-on). Fix in the next pass: one deliberate move per scope shot (push on a blip, pull to the whole city), already supported by the zoom parameter.
