# The Fifth Guest

A Forensics Pursuit level built in Ren'Py 8.5. The player documents and collects evidence at a crime scene, analyses it in the lab (DNA and fingerprints), then testifies as an expert witness in court.

**Play in the browser:** https://xh-ma.itch.io/the-fifth-guest

## Running the game

Open this folder in the Ren'Py launcher and choose **Launch Project**. From **Start**, pick where to begin:

| Mode | What it covers |
| --- | --- |
| Evidence Collection | The crime scene: photographs, presumptive blood tests, swabs, the fingerprint and packaging, then a results and mistakes review |
| Lab Scene | Starts in the lab with two blood swabs and a fingerprint photo already collected |
| Courtroom | Starts at the trial, examined by Lex Machina |

## Courtroom API key

Lex Machina's questions and the evaluation are generated live with the Google Gemini API.

- **Desktop:** create `game/.env` containing `GEMINI_API_KEY=your-key-here` (a free key is available at https://aistudio.google.com/). The file is ignored by git, so the key is never committed.
- **Web build:** each player types their own key when the courtroom starts.

If no key is set, a pop-up explains how to add one before the courtroom starts. If a key stops working (rejected, quota used up, no connection), a pop-up offers **Try again** or **Back to main menu**.

## Developer mode (for testing)

Developer mode is hidden from players: nothing in the game mentions it, and its shortcuts do nothing until it is switched on.

| Keys | What it does |
| --- | --- |
| Ctrl+Shift+D | Turn developer mode on or off |
| Ctrl+Shift+J | Jump-to-scene menu |
| Ctrl+Shift+H | Show or hide the state readout (route, evidence, score, lab tasks) |
| Hold Ctrl | Skip dialogue, including lines not seen yet |

The jump menu can start at:

- **Crime scene:** the study, or "all done, review mistakes", where everything is collected and the game goes straight to the results screens.
- **Lab:** the intro, the biology station, extraction done (qPCR next), quantified (PCR next), amplified (CE next), AFIS, or the allele table.
- **Courtroom:** from the top, the examination, or the evaluation.

While developer mode is on:

- Camera photos always score 100, and the camera can collect a photo without opening the viewfinder.
- The quick menu shows **Skip** and **Auto**.
- The lab notebook has a **Skip** button that finishes DNA extraction.
- The pour mini-games have **Fill**, and the allele table has **Fill all**.
- The qPCR and PCR plates have **Finish plate**, which fills, seals, spins and clears the plate.
- The courtroom answers each question for you, and loading pauses are shortened.

The keys and jump menu live in `game/dev_tools.rpy`. Other files check `dev_mode`, which that file defines, so keep the file even if you remove its key bindings.
