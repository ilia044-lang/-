# Shorts v2: Bubbles Don't Pop When They're Expensive

Rebuilt from the v2 film as true full-frame vertical video. Nothing uploaded.
Build: `python3 v2/shorts/build_shorts_v2.py a b` (needs the v2 sources in the session scratchpad; see v2/build/compose.py).

What changed from v1:
- 1080x1920 full frame. Real footage, photos, real pages and FRED charts are rendered directly in 9:16. Where a v1 number
  graphic is needed, it sits as a band over real footage that fills the frame. No 16:9 strip and no empty black.
- Big centred captions (66 px, was 54 px).
- Cover B corrected. Old cover said "They lent their customers the money" for 2000 and 2025. Nvidia invested in OpenAI; it did
  not lend. New cover: "LUCENT LENT. NVIDIA INVESTED." with "Lucent, 2000: lent its customers about $8.1B" and
  "Nvidia, 2025: pledged up to $100B to OpenAI, one of its biggest customers".
- Top source line updated: the Barron's page is now the real article (copy hosted by NYU Stern); the recreated magazine card and cash list are labelled "MAGAZINE CARD AND LIST ARE RECREATIONS".

- Covers now carry a real image (v1 covers were text only):
  A: NYSE trading floor photo (Carol M. Highsmith, Library of Congress, no known restrictions) + the real Barron's
  "Burning Up" headline, subhead and byline (copy hosted by NYU Stern), "207 DOT-COMS." and the hook.
  B: data center cooling units, Aurora, Colorado, 2026 (frame from Francisco Soto's footage, Public Domain Mark) + the real
  CNN Business headline of Sept 24, 2025 ("Welcome to the much bigger, messier era of 'too big to fail'"), full line, no photo.
  Credits are printed on each cover. The coverframe is the Short's first frame, and the subscribe tail returns to it.

- Final covers (chosen for click-through from cover_options/, Dec 25): A1 "10 MONTHS" (Amazon's cash left by Barron's count,
  NYSE floor photo) and B1 "$100B" (Nvidia to OpenAI, up to, one of its biggest customers; data center footage).
  A2 and B2 stay in cover_options/ as alternates.

Same as v1: narration slices, -14 LUFS, cover as the first 0.5 s, 2.5 s subscribe tail in the narrator's voice, each file under 10 MB.

## A: Burning Up
Title options:
1. In 2000, a Magazine Counted How Long 207 Dot-Coms Had Before the Cash Ran Out
2. The 2000 List That Gave Amazon About 10 Months of Cash

## B: Vendor financing
Title options:
1. Lucent Lent Its Customers Billions to Buy Its Gear. Now Look at Nvidia and OpenAI.
2. Lucent Lent. Nvidia Invested. Both Funded Their Own Customers.

## Description (both; add the film link after it is uploaded)
```
From the Era Mirror film "Bubbles Don't Pop When They're Expensive". Full story: [film link]
Sources are listed in the film's description. Narration is an AI voice. Sound effects: soundza.com
```
Upload settings: altered or synthetic content ON, playlist Money, not made for kids. Link the full film as the related video.
