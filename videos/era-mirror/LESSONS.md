# Era Mirror · lessons file

Read before every episode (video-director stage 2). Numbered rules; add new ones after each retention review.

## Content
1. Never invent a fact, number, date, quote or source. Each one needs two sources or one primary source. Single-source facts stay out of the hook and the title.
2. Live stories are re-checked on recording day and on upload day.
3. No graphic images: no bodies, no moment of a killing, no photos of victims or fallen soldiers.
4. Quotes stay short, with attribution. Song lyrics and other copyrighted texts are named, never shown or read.
5. Political subjects: facts only, no forecast, no verdict on a living politician.

## Text and voice
6. No long dashes (— or –) in narration, captions or on-screen text (Ilia's rule, Oct 2026).
7. Narration voice: Kokoro am_michael, speed 0.95 (Ilia's choice). English only on screen and in narration.
8. Captions: one SRT per episode, built from the narration timing.

## Visuals
9. Only public domain or freely licensed images, with a credit line on screen and in the description. No AP, UPI, Getty, Reuters.
10. No AI images of real people. 3D reconstructions carry a "3D RECONSTRUCTION" label.
11. Two eras, two grades: amber = the past, cyan = now. One palette, two fonts (Playfair Display, IBM Plex Mono).
12. Something changes on screen every 3 to 6 seconds.

## Retention
13. Known drop point: about 2:20. The first three minutes carry the strongest material, and two open loops are set up before 0:30.
14. No intro, no logo, no greeting. The first sentence is the hook.

## Production
15. Keep every episode's code, script, narration and assets in this repository (the Oct 2026 container reset lost the 1973 vs 2023 project, which lived outside the repo).
16. Music and sound effects are original (synthesized in build/synth_sfx.py) or from a licensed library with the license saved next to the files.

17. **Watch every archival clip, not just its title.** The "rabin_ch2" clip was the July 1994 speech to Congress, not 1992, and had burned-in Hebrew subtitles that a 16% crop didn't remove. Check 4–6 frames from the exact segment you use before putting a year on it.
18. **Title over video gets a dark top gradient.** Amber text directly over bright footage can't be read (1976, 1993, 2000 in the third-general film). gen.py vid() now adds it automatically when there is text.
19. **Shorts music bed = warm-reflective-pad.wav** (third-general/build/synth_pad.py): soft major chords, no drum, no noise, high-cut at 2.2 kHz. Ilia found the old beds (kick pulse and low drone) unpleasant on Shorts. Mix it 11 LU under the voice.
20. **No projector rattle or noise beds on Shorts.** Ilia called the synthesized old-projector sound "annoying background noise" (Lumière Short, 27.12.2026); it was removed. Voice, the warm pad and a few low hits only.
21. **Read the end card of every archival clip.** The EC "Best of" euro clip (I-038290) carries its own conditions: 20:33 to 24:15 is broadcast-only with music rights. Check each source clip's last frames for such notices and for broadcaster logos before choosing shots.
22. **No code-synthesized music or SFX in a finished video.** Ilia (31.12, euro Short): the numpy pad and hits "give away that Claude made it". After the rebuild he said "הרבה יותר טוב". The recipe that worked (euro-2002/build/build_audio.py):
   - Music: a human-composed track from Soundza (no AI-content flag), steady and quiet, about 11 LU under the voice and ducked another 5 dB while the narrator speaks.
   - Transitions: recorded whooshes, a deep boom on the big reveals, a reverse whoosh leading into them. Place each one by its Soundza sync_ms so the hit lands on the cut.
   - Foley that matches the picture: a ticking clock on a clock shot, a crowd and a firework on a midnight crowd, coins on coins, a rubber stamp on a stamp graphic. This is what makes it feel hand-made.
   - Stereo mix, -14 LUFS. Whisper-check the final file. Credit "Music and sound effects: soundza.com" in the description. Don't commit the raw Soundza files.
