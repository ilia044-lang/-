# UFO 1952 re-edit v2: part 3 (s10 to s14) and the full film, for the channel manager's check

Files (branch `videos`, `videos/era-mirror/ufo-1952/out/`):
- `ufo_v2_full.mp4`: the whole film, 9:17, 1920x1080, 30 fps. Parts 1 and 2 are the approved picture (0:00 to 5:28) unchanged; the sound is a new full mix.
- `ufo_v2_part3.mp4`: part 3 alone, cut from the full film at 5:27.98 (3:49).
- `part3_frames.jpg`: a frame every 2.5 s across part 3.
- `subtitles_en.srt`: full film, production labels removed.
- Loudness: -14.0 LUFS integrated, true peak -1.3 dBFS (whole film). Nothing uploaded.

Scenes: s10 press conference · s11 open the file · s12 what came next · s13 2026 · s14 end screen.

## What the brief asked, and where it is
| Brief item | Where | Status |
|---|---|---|
| Card "July 29 · 4:00 p.m. · Room 3E-869" | s10, 0:00, over the May 1952 Pentagon film, not on black | done |
| B2 then B3, real voices, no music under them | s10.3 (inversions, 9.0 s), s10.6 (Ramey, 6.1 s) | done; music gated to zero, no effects |
| "Warm air over cool air..." over a simple diagram | s10.4, labelled DIAGRAM | done |
| Samford s10.8/9 from the NARA 31 July film, word for word | s10.8 and s10.9 are his own voice from the reel, picture in lip sync | done, see below |
| Evening Star 29/30 July front pages, OCR highlight | 29 July under B2 (no highlight: the narration does not quote it); 30 July with "Natural Phenomena" highlighted | done |
| Keyhoe labelled as his claim | s10.10 lower third "His claim, on the record" | done |
| s11 "Now open the file.", highlight only printed words, Holcomb as Ruppelt words it | s11 | done |
| s12.3 "Project Blue Book closed on December 17, 1969." | s12, the date typed over a darkened 1947 Washington wide shot (fixed 22 Dec: it first sat on the 26 July 1952 memo, see FIXES_NOTES.md) | done |
| s13.4 CBS adviser line; new ending | s13 | done |
| s14 last 20 s clear, "Subscribe to Era Mirror." in the last 2-2.5 s, small pill | end screen is 20.6 s; the line starts 2.30 s before the end; pill pops with it | done |
| Real recorded sound effects, licenses logged | whole film, see Sound | done except the radar ping |

## Words checked against the recordings
- **B2** (AU1, DOW-UAP-PR171 Part 1, 14:20.55 to 14:29.55): "Temperature inversions in the atmosphere can cause an image from somewhere else to be reflected in positions where it is not." Checked with Whisper (small.en) and a forced alignment; matches the on-screen text.
- **B3** (AU2, DOW-UAP-PR172 Part 2, 28:21.65, 6.1 s): "There's no special policy as a result of these reports. We have a standard operating procedure..." Two Whisper models agree. **Trimmed**: the next words are unclear on the tape ("investigation" vs "justification"), so the bite ends after "procedure".
- **Samford, 31 July film** (NARA 111-LC-30875): "...reports that have been made by credible observers of relatively incredible things." (1:58.1) and "...the recent sightings are in no way connected with any secret development by any department of the United States." (3:21.4). Both checked word for word. A second take later in the reel says "agency" instead of "department"; it is not used.
- **Keyhoe** in the same reel says: "With all due respect to the Air Force, I believe that some of them will prove to be of interplanetary origin." Used as picture only; the narration states it as his claim.

## Deviations, and why
- **B2 speaker is not named.** The tape does not say who answers (possibly Capt. Roy James, who handled radar questions per Ruppelt, but not confirmed). The lower third says only "Pentagon press conference · July 29, 1952". The picture under it is the 29 July Evening Star front page and 1952 weather-balloon film, so no face is implied to be the speaker.
- **B3 picture**: F-94 stills, not a person, so Ramey is not matched to a face he is not.
- **The headline**: Ruppelt's book gives it as "AIR FORCE DEBUNKS SAUCERS AS JUST NATURAL PHENOMENA". The real Evening Star line of 30 July is "Pentagon Says 'Saucers' Are Natural Phenomena Caused by Inversion". So Ruppelt's words are shown as a typed quote, labelled "The headlines, as Edward Ruppelt recalled them", then the real page with only the printed words "Natural Phenomena" highlighted.
- **Room 3E-869** comes from one source only (CNN's report on the release). It sits in the card, not in the narration, hook or title.
- **Haines** (s12.2): the CIA PDF of the 1997 study (DOC_0005516126) redirects to the cia.gov home page from here, so the page scan could not be shown. The quote is typed and attributed: "...the panel recommended that the National Security Council debunk UFO reports..." (Gerald K. Haines, CIA, 1997).
- **Not used**: the Gen. Bradley film of March 1952 (it would imply it shows the press conference), and Willy Ley as a person (only the Chronoscope studio shot is used, credited).
- **Cards on black**: part 3 adds two ("Still unknowns.", "You can read the record yourself."). Eight in the film.
- **Reconstructions** stay labelled: the night sky with the star (RECONSTRUCTION), the inversion diagram (DIAGRAM), the July calendar ("after Edward Ruppelt").

## Checklist (part 3)
- No still longer than 6 s except under voice bites: the longest are the F-94 stills under B3 (bite) and the Samford studio frame; checked on the frame sheet.
- No AI images of people; no music under the 1952 voices; no "aliens" or "cover-up" language in narration or on screen (Keyhoe's belief is his, labelled).
- 2,600 mph = Langley and Chop attribution are in parts 1-2, unchanged.
- No long dashes in narration or on-screen text.

## Sound
- Mix: narration and bites (-16 LUFS stem), music bed (silent from 0.4 s before to 0.4 s after every 1952 voice), effects (none under the bites), mastered two-pass to -14 LUFS.
- Effects are now **real recordings** from Soundza (free commercial license, no attribution required): typewriter, paper page, newspaper page, camera shutter, jet flyby (Chicago air show), ticking clock, old phone ring, radio static, tape hiss, switch click, night crickets. One file per effect kind (`assets/audio/sfx_real/`, list in `SOUNDZA-LICENSE.txt`). None is marked AI-made.
- Still synthesized: the radar ping. I found no recorded radar-scope ping; the catalogue has UI pings only.
- Not placed (no matching file): "airport", "burn", "drone_up" cues, 4 events.
- Blocked from this environment on 21 Dec 2026: freesound.org and api.openverse.org (proxy: no rule allows the host), soundza.com direct. Soundza worked through its connector.
- Optional description line: "Sound effects: soundza.com".

## Three places part 3 is weaker than the bar
1. **The press conference has no picture.** No film of the 29 July room exists in what I could find; the voices play over the Star pages, period film and stills. The 31 July reel is the closest real picture and carries s10.7 to s10.10.
2. **B2 speaker unknown.** Naming him would need a second source (a transcript naming who answered at 14:20).
3. **s13 (2026)** is code-built: file list and memo rows, no document images from the release itself.
