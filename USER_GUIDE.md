# User Guide: Intelligent CC Generation

Welcome to the Intelligent CC Generation CLI. This tool analyzes your video files to suggest **non-speech closed captions** (like `[car horn]`, `[glass breaking]`, or `[dog barking]`) and exports them directly as editor-ready SRT files.

Because this tool is built for accessibility editors at PlanetRead, it follows a **precision-first** philosophy. It favors accuracy over volume, actively avoiding cluttering the captions with low-impact background noise unless there is clear evidence that the sound matters to the scene.

---

## 1. Installation

You need Python 3.11 or 3.12 installed on your system.

### Option A: Standard Install (For fast pipeline testing)
This installs the tool with a "fixture" detector that always returns dummy test data.
```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e .
```

### Option B: Real ML Install (For testing with real videos)
If you want to extract audio and detect sounds from *actual* video files, you need to install the Machine Learning dependencies. You will also need `ffmpeg` installed on your system (`brew install ffmpeg` on macOS, or `apt install ffmpeg` on Linux).

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[ml]"
```

---

## 2. How to Run the Tool

The main command is `ccgen suggest`. You pass it an input video, an output path for the SRT, and an output path for the JSON explainability report.

### Running with a real video
If you installed the ML dependencies (Option B), you can analyze a real video using `--detector ast`:

```bash
ccgen suggest my_video.mp4 \
    --detector ast \
    --out captions.srt \
    --report decisions.json
```

**What happens?**
1. The tool extracts the audio track using FFmpeg.
2. It uses an Audio Spectrogram Transformer (AST) to identify sounds across 527 different categories.
3. It filters out human speech (which is handled by separate speech-to-text tools).
4. It scores the detected sounds based on their confidence and category priority.
5. It generates `captions.srt` with the accepted sounds.

---

## 3. Understanding the Outputs

### The SRT File (`captions.srt`)
This is a standard subtitle file that can be loaded into Premiere Pro, VLC, or any captioning software. It only contains sounds that the tool **accepted**.

```srt
1
00:00:01,000 --> 00:00:01,800
[car horn]
```

### The JSON Report (`decisions.json`)
This is an audit log. Because we prioritize precision, the tool might detect a sound but decide to **reject** it (for instance, a quiet background murmur). The JSON report tells you exactly *why* every decision was made.

Example snippet of a rejected sound:
```json
{
  "event_id": "evt_ast_0002",
  "label": "background music",
  "decision": "rejected",
  "decision_score": 0.35,
  "caption_text": null,
  "reasons": [
    "audio confidence 0.88 >= floor 0.55",
    "ambient class penalty applied for background music",
    "no visual reaction evidence available",
    "decision score 0.35 below threshold 0.65"
  ]
}
```

---

## 4. Why did a sound get rejected? (Scoring Rules)

If you know a sound is in your video, but it didn't show up in the SRT file, check the `decisions.json` report. It was likely rejected by the scoring engine.

The scoring engine applies the following rules:

1. **Audio Floor**: Any sound with an ML confidence score below `0.55` is instantly rejected.
2. **High-Priority Bonus**: Critical sounds like `gunshot`, `alarm`, `explosion`, `crash`, `baby crying`, and `scream` get a score boost and have a lower threshold for acceptance.
3. **Ambient Penalty**: Background sounds like `background music`, `traffic noise`, or `wind` get a severe score penalty. They will almost always be rejected *unless* the tool detects that a character visually reacted to the sound.

This ensures the captions remain clean, readable, and genuinely useful for deaf and hard-of-hearing viewers.
