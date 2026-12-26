<p align="center"><img src="docs/hero.svg" alt="vaani: public services that speak your language, and listen" width="100%"></p>

<p align="center">
<a href="https://github.com/harshita-phulwani/vaani/actions/workflows/ci.yml"><img alt="CI status" src="https://github.com/harshita-phulwani/vaani/actions/workflows/ci.yml/badge.svg"></a>
<img alt="python: 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776ab?style=flat-square">
<img alt="dependencies: none" src="https://img.shields.io/badge/dependencies-none-2ea44f?style=flat-square">
<img alt="cost: free" src="https://img.shields.io/badge/cost-free-2ea44f?style=flat-square">
<img alt="license: MIT" src="https://img.shields.io/badge/license-MIT-555?style=flat-square">
</p>

**Many people would rather speak than fill in a form, and few speak only one language at a time.** Vaani (वाणी, "speech") takes complaints, checks tickets and answers scheme questions in English, Hindi, Hinglish, Tamil and Bengali. Callers can switch language mid-call, interrupt, or ask for a person.

<p align="center"><img src="docs/app.png" alt="Conversation that starts in Hinglish and switches to Hindi" width="85%"></p>

## Results

<p align="center"><img src="docs/results.svg" alt="Bar chart: 100 percent of calls completed with no errors, 99.9 percent with 40 percent of words garbled, 92.4 percent with exact matching" width="100%"></p>

| Calls completed | No errors | 20% of words garbled | 40% garbled |
|---|---|---|---|
| English | 100.0% | 99.8% | 99.7% |
| Hindi | 100.0% | 100.0% | 100.0% |
| Hinglish | 100.0% | 100.0% | 99.9% |
| Tamil | 100.0% | 100.0% | 99.9% |
| Bengali | 100.0% | 100.0% | 99.9% |

Measured on 1,000 [simulated calls](src/vaani/callers.py) per cell. The simulated callers use phrases the agent already knows, so this tests the dialogue and not real speech. The agent itself needs 1.1 ms per turn (95th percentile), before speech recognition and synthesis.

## Quick start

```sh
pip install git+https://github.com/harshita-phulwani/vaani
vaani serve
```

Open http://127.0.0.1:8080 and press **Speak**, or type. `vaani chat` works in the terminal:

```text
> ward 12 mein paani nahi aa raha
Ward 12 mein paani ki shikayat. Darj kar doon?
> haan
Ho gaya. Aapka ticket number 4001 hai.
> पेंशन योजना
आवेदक की उम्र कितनी है?
```

## How it works

```mermaid
flowchart LR
  A[Browser listens] --> B[Which language<br/>is this turn in?]
  B --> C[Meaning, despite<br/>misheard words]
  C --> D{Dialogue}
  D -->|missing detail| E[Ask]
  D -->|complete| F[Confirm, then save]
  D -->|emergency, request<br/>or 3 misunderstandings| G[Person, with a summary]
  E & F & G --> H[Browser speaks]
  H -.->|caller interrupts| A
```

- **Interruptions are taken seriously.** If you cut off the question, your "yes" does not count as consent, so Vaani asks again.
- **Numbers the way people say them:** `२ लाख`, `do lakh` and `1,50,000`.
- **A handoff carries the context,** so callers do not have to repeat themselves.
- **Emergencies come first.** Vaani says to call 112 right away.

## Privacy

Vaani keeps transcripts in memory only and does not log them. **The browser does the speech recognition, and Chrome sends that audio to Google.** Typing avoids this. A private deployment needs a local speech model.

## Limits

- It has not been tested with real callers. Speech recognition accuracy is not measured here.
- One person wrote the phrases and translations. Native speakers should review them, Tamil and Bengali above all.
- The pension rule is invented, and tickets go to a local SQLite file rather than a real department.

## Development

```sh
git clone https://github.com/harshita-phulwani/vaani
cd vaani
pip install -e .
python -m unittest discover -s tests
python benchmarks/run.py          # rewrites benchmarks/results.json
```

The parts: [agent](src/vaani/agent.py), [text](src/vaani/text.py), [lexicon](src/vaani/lexicon.py), [web page](src/vaani/web/index.html).

## License

[MIT](LICENSE)
