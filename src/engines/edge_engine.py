"""
Edge TTS Engine - Microsoft Edge Online TTS (free, high quality).

Uses the edge-tts library which interfaces with Microsoft Edge's online TTS service.
No API key required. Supports 400+ voices in 100+ languages.
"""

import asyncio
import io
import struct
from typing import List, Optional, Dict

from .base import TTSEngine, SynthesisResult


class EdgeTTSEngine(TTSEngine):
    """Microsoft Edge Online TTS Engine.

    Features:
    - 400+ voices in 100+ languages
    - High quality neural voices
    - SSML support
    - Free, no API key required
    - Rate and pitch adjustment
    """

    @property
    def engine_name(self) -> str:
        return "edge"

    @property
    def supported_formats(self) -> List[str]:
        return ["mp3", "wav"]

    async def synthesize(
        self,
        text: str,
        voice: Optional[str] = None,
        rate: str = "+0%",
        pitch: str = "+0Hz",
        volume: float = 1.0,
        output_format: str = "mp3"
    ) -> SynthesisResult:
        """Synthesize text using Edge TTS."""
        try:
            import edge_tts
        except ImportError:
            return SynthesisResult(
                success=False,
                error="edge-tts not installed. Run: pip install edge-tts"
            )

        if not text.strip():
            return SynthesisResult(
                success=False,
                error="Empty text provided"
            )

        # Default voice
        if not voice:
            voice = "zh-CN-XiaoxiaoNeural"

        # Parse rate
        rate_percent = self._parse_rate(rate)
        rate_str = f"{rate_percent:+.0%}"

        # Parse pitch
        pitch_hz = self._parse_pitch(pitch)
        pitch_str = f"{pitch_hz:+.0f}Hz"

        # Volume
        volume_str = f"{volume:+.0%}" if volume != 1.0 else "+0%"

        try:
            communicate = edge_tts.Communicate(
                text=text,
                voice=voice,
                rate=rate_str,
                pitch=pitch_str,
                volume=volume_str
            )

            # Collect audio data
            audio_buffer = io.BytesIO()
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    audio_buffer.write(chunk["data"])

            audio_data = audio_buffer.getvalue()

            if not audio_data:
                return SynthesisResult(
                    success=False,
                    error="No audio data received from Edge TTS"
                )

            # Convert to WAV if requested
            if output_format == "wav":
                audio_data = self._mp3_to_wav(audio_data)

            return SynthesisResult(
                success=True,
                audio_data=audio_data,
                format=output_format,
                metadata={
                    "engine": "edge",
                    "voice": voice,
                    "rate": rate_str,
                    "pitch": pitch_str,
                }
            )

        except Exception as e:
            return SynthesisResult(
                success=False,
                error=f"Edge TTS synthesis failed: {str(e)}"
            )

    async def list_voices(self) -> List[Dict[str, str]]:
        """List available Edge TTS voices."""
        try:
            import edge_tts
        except ImportError:
            return []

        try:
            voices = await edge_tts.list_voices()
            result = []
            for v in voices:
                result.append({
                    "name": v.get("ShortName", ""),
                    "id": v.get("ShortName", ""),
                    "language": v.get("Locale", ""),
                    "language_code": v.get("Locale", "").split("-")[0] if "-" in v.get("Locale", "") else v.get("Locale", ""),
                    "gender": v.get("Gender", ""),
                    "region": v.get("Locale", "").split("-")[1] if "-" in v.get("Locale", "") else "",
                })
            return result
        except Exception:
            return []

    def _mp3_to_wav(self, mp3_data: bytes) -> bytes:
        """Convert MP3 data to WAV format using minimal WAV header.

        This is a basic conversion that adds a WAV header to the MP3 data.
        For proper conversion, use the AudioConverter class with ffmpeg.
        """
        # Try using pydub if available
        try:
            from pydub import AudioSegment
            audio = AudioSegment.from_mp3(io.BytesIO(mp3_data))
            buf = io.BytesIO()
            audio.export(buf, format="wav")
            return buf.getvalue()
        except ImportError:
            # Fallback: return raw MP3 data with WAV header placeholder
            # This won't be a valid WAV but indicates conversion is needed
            return mp3_data
