# Demo (about 3 minutes, offline)

Open `demo/index.html` in a browser. It replays the **recorded** answers of Gemini 3.8 Flash from our experiment; no
internet, API key or live AI call is needed. Build it with `python3 src/build_demo.py` (standard library only; needs the
local data files). `index.html` contains abstracts and short quotes from the papers; the rights stay with the publishers.

![Demo: trial T015](screenshot.png)

Show it after slide 3 or slide 5 of `slides/Team21_Final.pptx`. Space = next step, R = start again.

1. **T015, AI gets it right.** Ask the class: "Does the abstract say that allocation was hidden?" Press Space: the AI
   gives 2 of 10 from the abstract. Press Space: 8 of 10 from the full paper, with the sentence it used. Press Space:
   PEDro also says 8.
2. **T139, AI is too generous.** Press Space three times: the AI gives 8, PEDro 6. Click item 9: the AI accepted
   "intention to treat", but the paper does not state it.
3. **T114, who is right?** The AI gives 7, PEDro 6. The paper says "assessor-blinded", but PEDro says No on item 7.
4. **If there is time:** the TIDieR tab compares the AI with our two physiotherapists. Anyone can pick another of the 40 trials.

If asked "Is this live?": no, these are the saved answers that we evaluated. T015 is a good case that we chose; on
average the full-paper score is 0.8 points off (40 trials).
