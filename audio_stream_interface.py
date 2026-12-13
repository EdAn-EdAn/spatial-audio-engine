"""Sanitized audio streaming interface for WASAPI loopback capture & playback."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, List, Literal, Optional, Tuple

SourceMode = Literal["stream", "test_orbit", "demo_movie", "demo_music", "file"]


@dataclass(frozen=True)
class AudioDeviceInfo:
    """Enumerated Windows WASAPI loopback, input, or output endpoint."""

    device_id: int
    name: str
    is_loopback: bool
    channels: int
    default_sr: int
    api: str


class AudioStreamInterface(ABC):
    """Non-blocking dual-callback audio stream manager contract."""

    QUEUE_MAX_CHUNKS: int = 32
    FFT_BINS: int = 64

    @staticmethod
    @abstractmethod
    def get_devices() -> Tuple[List[Dict], List[Dict]]:
        """Return (input_and_loopback_devices, output_devices)."""

    @abstractmethod
    def set_devices(self, in_id: Optional[int], out_id: Optional[int]) -> None:
        """Bind active capture and headphone playback device IDs."""

    @abstractmethod
    def set_source_mode(self, mode: SourceMode) -> None:
        """Switch between live WASAPI loopback, synthetic demos, or WAV file."""

    @abstractmethod
    def load_audio_file(self, filepath: str) -> bool:
        """Load a WAV file normalized to float32 stereo [-1.0, 1.0]."""

    @abstractmethod
    def start(self) -> None:
        """Open non-blocking input and output streams at 48 kHz / 512 frames."""

    @abstractmethod
    def stop(self) -> None:
        """Drain queue and terminate active audio streams cleanly."""
