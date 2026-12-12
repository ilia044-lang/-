"""Narration split into scenes. Each scene: list of (spoken fragment, caption). Captions: '|' new line, {key} highlighted."""
LINES = [
 [("Nvidia's CEO quit, and came back, in eleven days.", "NVIDIA'S CEO | {QUIT} · CAME {BACK}")],
 [("A forty-five billion dollar data center stalled.", "{$45B} DATA CENTER | STALLED")],
 [("Anthropic went public, the biggest I P O ever.", "BIGGEST {IPO} EVER")],
 [("And your S&P 500? Down just ten percent.", "YOUR S&P 500? | {−9.6%}"),
  ("Here's what you're missing.", "WHAT YOU'RE {MISSING}")],
 [("If you own the S&P 500, you own the A I trade.", "OWN THE S&P = | OWN THE {AI TRADE}"),
  ("And Nvidia, the heart of that trade, is down forty-seven percent from the top.", "NVIDIA | {−46.7%} FROM THE TOP")],
 [("So I pulled the prices, the spending, the debt, and the biggest bubbles of the last forty years.", "PRICES · SPENDING · {DEBT}"),
  ("Three questions.", "{3} QUESTIONS"),
  ("Is it already popping? Is the money real?", ""),
  ("And is this two thousand all over again, or nineteen ninety-eight?", "{2000} OR {1998}?"),
  ("That last one matters most, and the answer might surprise you.", "")],
]
