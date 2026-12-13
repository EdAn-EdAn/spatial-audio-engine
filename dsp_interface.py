"""Sanitized DSP interface specification for AURA 3D Spatial Audio Engine.

Defines the public contracts for virtual 7.1 speaker placement, Woodworth
spherical-head ITD/ILD modeling, mid/side dialogue isolation, and real-time
binaural rendering without exposing proprietary tuning internals.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, Tuple


@dataclass(frozen=True)
class DSPParametersSpec:
    """Real-time tunable DSP parameters for spatialization."""

    soundstage_width: float = 1.3   # 0.0 to 2.0 (1.0 = nominal stereo)
    dialogue_boost: float = 4.0     # 0.0 to 12.0 dB (900-3800 Hz formant band)
    room_size: float = 0.45         # 0.0 (dry) to 1.0 (large hall)
    bass_punch: float = 3.5         # 0.0 to 10.0 dB (LFE <= 100 Hz)
    reverb_decay: float = 0.8       # 0.1 to 2.5 seconds
    crossfeed: float = 0.45         # 0.0 to 1.0 headphone crossfeed
    bypass: bool = False


@dataclass
class VirtualSpeakerNode:
    """Represents a virtual speaker positioned in 3D space around the listener."""

    name: str
    azimuth_deg: float      # 0 = Center, -/+35 = Front, -/+90 = Surround, -/+140 = Rear
    distance_m: float = 2.0
    elevation_deg: float = 0.0


class SpatializerDSPInterface(ABC):
    """Abstract contract for the 8-stage real-time 3D binaural DSP pipeline."""

    SAMPLE_RATE_HZ: int = 48000
    BUFFER_SIZE_SAMPLES: int = 512
    HEAD_RADIUS_M: float = 0.0875
    SOUND_SPEED_MPS: float = 343.0

    @abstractmethod
    def update_parameters(self, new_params: DSPParametersSpec) -> None:
        """Atomically swap active DSP tuning parameters."""

    @abstractmethod
    def update_speaker_position(
        self, name: str, azimuth_deg: float, distance_m: float = 2.0
    ) -> None:
        """Reposition a virtual 7.1 speaker node from the radar UI."""

    @abstractmethod
    def calculate_itd_ild(
        self, azimuth_deg: float
    ) -> Tuple[float, float, float, float]:
        """Compute Woodworth ITD (samples) and head-shadow ILD (linear gains).

        Returns:
            (delay_left_samples, delay_right_samples, gain_left, gain_right)
        """

    @abstractmethod
    def process(self, audio_in):
        """Process a stereo float32 buffer of shape (N, 2) in [-1.0, 1.0]."""
