"""
pyttsx3 TTS Engine - Offline cross-platform TTS using system speech synthesizers.

Uses pyttsx3 which wraps system speech engines:
- Windows: SAPI5
- macOS: NSSpeechSynthesizer
- Linux: espeak
"""

import io
import asyncio
from typing import List, Optional, Dict

from .base import TTSEngine, SynthesisResult


class Pyttsx3TTSEngine(TTSEngine):
    """pyttsx3 Offline TTS Engine.

    Features:
    - Works offline
    - Cross-platform (Windows, macOS, Linux)
    - Uses system speech synthesizers
    - No API key or internet required
    """

    def __init__(self):
        self._driver = None

    def _get_driver(self):
        """Lazy initialization of pyttsx3 driver."""
        if self._driver is None:
            try:
                import pyttsx3
                self._driver = pyttsx3.init()
            except ImportError:
                raise ImportError("pyttsx3 not installed. Run: pip install pyttsx3")
            except Exception as e:
                raise RuntimeError(f"Failed to initialize pyttsx3: {str(e)}")
        return self._driver

    @property
    def engine_name(self) -> str:
        return "pyttsx3"

    @property
    def supported_formats(self) -> List[str]:
        return ["wav"]

    async def synthesize(
        self,
        text: str,
        voice: Optional[str] = None,
        rate: str = "+0%",
        pitch: str = "+0Hz",
        volume: float = 1.0,
        output_format: str = "wav"
    ) -> SynthesisResult:
        """Synthesize text using pyttsx3."""
        if not text.strip():
            return SynthesisResult(
                success=False,
                error="Empty text provided"
            )

        try:
            driver = self._get_driver()

            # Set voice
            if voice:
                voices = driver.getProperty("voices")
                for v in voices:
                    if voice.lower() in v.id.lower() or voice.lower() in v.name.lower():
                        driver.setProperty("voice", v.id)
                        break

            # Set rate
            rate_multiplier = self._parse_rate(rate)
            current_rate = driver.getProperty("rate")
            driver.setProperty("rate", int(current_rate * rate_multiplier))

            # Set volume
            driver.setProperty("volume", volume)

            # Save to buffer
            buf = io.BytesIO()
            driver.save_to_file(text, buf)
            driver.runAndWait()

            audio_data = buf.getvalue()

            if not audio_data:
                # Fallback: try writing to temp file
                import tempfile
                import os
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                    tmp_path = tmp.name
                try:
                    driver.save_to_file(text, tmp_path)
                    driver.runAndWait()
                    with open(tmp_path, "rb") as f:
                        audio_data = f.read()
                finally:
                    if os.path.exists(tmp_path):
                        os.unlink(tmp_path)

            if not audio_data:
                return SynthesisResult(
                    success=False,
                    error="No audio data produced by pyttsx3"
                )

            return SynthesisResult(
                success=True,
                audio_data=audio_data,
                format="wav",
                metadata={
                    "engine": "pyttsx3",
                    "voice": voice or "default",
                }
            )

        except ImportError as e:
            return SynthesisResult(success=False, error=str(e))
        except Exception as e:
            return SynthesisResult(
                success=False,
                error=f"pyttsx3 synthesis failed: {str(e)}"
            )

    async def list_voices(self) -> List[Dict[str, str]]:
        """List available pyttsx3 voices."""
        try:
            driver = self._get_driver()
            voices = driver.getProperty("voices")
            result = []
            for v in voices:
                voice_id = v.id
                name = v.name
                # Try to extract language from voice properties
                lang = ""
                if hasattr(v, "languages") and v.languages:
                    lang = str(v.languages[0]) if v.languages else ""
                elif hasattr(v, "language"):
                    lang = str(v.language)

                result.append({
                    "name": name,
                    "id": voice_id,
                    "language": lang,
                    "language_code": lang.split("_")[0] if "_" in lang else lang.split("-")[0] if "-" in lang else lang,
                    "gender": "",
                    "region": "",
                })
            return result
        except Exception:
            return []
