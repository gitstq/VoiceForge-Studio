"""
TTS Engine Base Class - Abstract interface for all TTS engines.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any


@dataclass
class SynthesisResult:
    """Result of a TTS synthesis operation."""
    success: bool = False
    audio_data: bytes = b""
    format: str = "mp3"
    duration: float = 0.0
    sample_rate: int = 0
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class VoiceInfo:
    """Information about a TTS voice."""
    name: str = ""
    id: str = ""
    language: str = ""
    language_code: str = ""
    gender: str = ""
    region: str = ""

    def to_dict(self) -> Dict[str, str]:
        return {
            "name": self.name,
            "id": self.id,
            "language": self.language,
            "language_code": self.language_code,
            "gender": self.gender,
            "region": self.region,
        }


class TTSEngine(ABC):
    """Abstract base class for TTS engines."""

    @property
    @abstractmethod
    def engine_name(self) -> str:
        """Return the engine name."""
        pass

    @property
    @abstractmethod
    def supported_formats(self) -> List[str]:
        """Return list of supported output formats."""
        pass

    @abstractmethod
    async def synthesize(
        self,
        text: str,
        voice: Optional[str] = None,
        rate: str = "+0%",
        pitch: str = "+0Hz",
        volume: float = 1.0,
        output_format: str = "mp3"
    ) -> SynthesisResult:
        """Synthesize text to speech.

        Args:
            text: Text to synthesize
            voice: Voice name or ID
            rate: Speech rate adjustment (e.g., "+20%", "-10%")
            pitch: Pitch adjustment (e.g., "+10Hz", "-5Hz")
            volume: Volume level 0.0-1.0
            output_format: Desired output format (mp3, wav, ogg)

        Returns:
            SynthesisResult with audio data or error
        """
        pass

    @abstractmethod
    async def list_voices(self) -> List[Dict[str, str]]:
        """List available voices.

        Returns:
            List of voice info dictionaries
        """
        pass

    async def is_available(self) -> bool:
        """Check if the engine is available on this system."""
        try:
            voices = await self.list_voices()
            return len(voices) > 0
        except Exception:
            return False

    def _parse_rate(self, rate_str: str) -> float:
        """Parse rate string to multiplier.

        Args:
            rate_str: Rate string like "+20%", "-10%", "+0%"

        Returns:
            Rate multiplier (1.0 = normal)
        """
        rate_str = rate_str.strip().replace("%", "").replace(" ", "")
        try:
            value = float(rate_str)
            return 1.0 + (value / 100.0)
        except ValueError:
            return 1.0

    def _parse_pitch(self, pitch_str: str) -> float:
        """Parse pitch string to Hz offset.

        Args:
            pitch_str: Pitch string like "+10Hz", "-5Hz", "+0Hz"

        Returns:
            Pitch offset in Hz
        """
        pitch_str = pitch_str.strip().replace("Hz", "").replace(" ", "")
        try:
            return float(pitch_str)
        except ValueError:
            return 0.0
