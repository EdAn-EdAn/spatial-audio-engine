<p align="center">
  <img src="hero_banner.svg" alt="AURA 3D Spatial Audio Engine Banner" width="100%"/>
</p>

# AURA 3D Spatial Audio Engine

Real-time **48 kHz / 512-sample** binaural spatializer and channel-separation DSP engine that transforms flat Windows stereo audio into an externalized **virtual 7.1 surround soundstage** on standard headphones—without virtual audio cables.

> **Architecture Explainer:** Watch [`explainer_demo.mp4`](explainer_demo.mp4) for a 4:3 Ligne-Claire walkthrough of the 8-stage DSP pipeline, Woodworth ITD/ILD acoustics, and observed real-time benchmarks.

<p align="center"><a href="explainer_demo.mp4"><img src="explainer_preview.gif" alt="Watch 4:3 Architecture Explainer (click for full MP4 with audio)" width="85%" /></a></p>

---

## Key Capabilities

- **Native WASAPI Loopback Capture:** Non-blocking dual-callback streaming via `PyAudioWPatch` with a bounded `Queue(maxsize=32)` and 64-bin FFT metering ([`audio_stream_interface.py`](audio_stream_interface.py)).
- **Mid/Side Dialogue Isolation:** Extracts center speech via a `900–3800 Hz` Butterworth bandpass filter and subtracts `0.65×` phantom center bleed from Front L/R for crisp lateral separation ([`dsp_interface.py`](dsp_interface.py)).
- **Virtual 7.1 Binaural HRTF:** Computes Woodworth spherical-head Interaural Time Difference (ITD) and Interaural Level Difference (ILD) across 8 virtual speaker nodes (`C`, `FL`, `FR`, `SL`, `SR`, `RL`, `RR`, `LFE`), paired with a `1800 Hz` contralateral head-shadow lowpass and a `7200 Hz` (`Q=2.0`) rear pinna notch ([`presets_catalog.json`](presets_catalog.json)).
- **Acoustic Room & Soft Limiter:** 4 early reflection taps (`18–62 ms`), 4 parallel comb reverberation filters (`29.7–43.7 ms`), and `tanh()` soft-clipping above `0.95`.

---

## 8-Stage DSP Pipeline

<p align="center">
  <img src="architecture_diagram.svg" alt="8-Stage DSP Pipeline Architecture" width="100%"/>
</p>

---

## Observed Performance & Benchmarks

Measured on `48000 Hz` stereo float32 frames (`512` samples/buffer, `10.67 ms` real-time frame deadline) across all 5 presets ([`benchmark_summary.json`](benchmark_summary.json)):

<p align="center">
  <img src="dsp_performance.svg" alt="DSP Latency by Preset" width="100%"/>
</p>

| Preset | Mean Latency | p95 Latency | Soundstage Width | Dialogue Boost | Room Size |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Movie Theater** | `1.96 ms` | `2.33 ms` | `1.60×` | `+6.0 dB` | `0.65` |
| **Music Studio** | `2.20 ms` | `2.89 ms` | `1.15×` | `+1.0 dB` | `0.25` |
| **Dialogue / Podcast** | `2.34 ms` | `3.00 ms` | `0.85×` | `+9.0 dB` | `0.10` |
| **Gaming 3D** | `3.67 ms` | `5.57 ms` | `1.80×` | `+3.0 dB` | `0.20` |
| **Bypass (Flat)** | `0.0031 ms` | `0.0037 ms` | `1.00×` | `0.0 dB` | `0.00` |

- **Unit Test Suite:** `8 / 8` tests passed in `0.326 s` (`tests.test_dsp` + `tests.test_stream`).

---

## Repository Contents

- [`dsp_interface.py`](dsp_interface.py) — Sanitized 8-stage `SpatializerDSPInterface`, `DSPParametersSpec`, and `VirtualSpeakerNode` contracts.
- [`audio_stream_interface.py`](audio_stream_interface.py) — Non-blocking WASAPI loopback and playback stream manager interface.
- [`presets_catalog.json`](presets_catalog.json) — 7.1 speaker coordinates, IIR filter cutoffs, and 5 tuned preset profiles.
- [`test_dsp_protocol.py`](test_dsp_protocol.py) — Protocol and Woodworth ITD/ILD symmetry verification tests.
- [`benchmark_summary.json`](benchmark_summary.json) — Observed unit test and per-preset latency metrics.
- [`requirements.txt`](requirements.txt) — Python dependencies (`numpy`, `scipy`, `sounddevice`, `PyQt6`, `pyaudiowpatch`).
- [`explainer_demo.mp4`](explainer_demo.mp4) — 4:3 (`1280×960` @ 30 fps) Ligne-Claire architecture explainer video.
- [`explainer_preview.gif`](explainer_preview.gif) — Animated 4:3 (`640×480`) README preview of the architecture explainer.

---

## Verify Protocol Tests

```powershell
python -m unittest test_dsp_protocol.py -v
```
