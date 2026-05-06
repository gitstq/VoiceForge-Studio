"""
System TTS Engine - Uses platform-native TTS commands.

Fallback engine that uses system commands:
- macOS: `say` command
- Linux: `espeak` or `espeak-ng` command
- Windows: PowerShell SAPI
"""

import asyncio
import io
import os
import platform
import subprocess
import tempfile
from typing import List, Optional, Dict

from .base import TTSEngine, SynthesisResult


class SystemTTSEngine(TTSEngine):
    """System Native TTS Engine.

    Features:
    - Zero dependencies (uses system commands)
    - Works on macOS (say), Linux (espeak), Windows (PowerShell)
    - Always available as fallback
    """

    @property
    def engine_name(self) -> str:
        return "system"

    @property
    def supported_formats(self) -> List[str]:
        return ["wav", "mp3"]

    @property
    def _platform(self) -> str:
        return platform.system().lower()

    @property
    def _command(self) -> Optional[str]:
        """Get the system TTS command."""
        if self._platform == "darwin":
            return "say"
        elif self._platform == "linux":
            for cmd in ["espeak-ng", "espeak"]:
                try:
                    subprocess.run([cmd, "--version"], capture_output=True, check=True)
                    return cmd
                except (FileNotFoundError, subprocess.CalledProcessError):
                    continue
        elif self._platform == "windows":
            return "powershell"
        return None

    async def synthesize(
        self,
        text: str,
        voice: Optional[str] = None,
        rate: str = "+0%",
        pitch: str = "+0Hz",
        volume: float = 1.0,
        output_format: str = "wav"
    ) -> SynthesisResult:
        """Synthesize text using system TTS."""
        if not text.strip():
            return SynthesisResult(success=False, error="Empty text provided")

        cmd = self._command
        if not cmd:
            return SynthesisResult(
                success=False,
                error=f"No system TTS command found for {self._platform}"
            )

        # Create temp file for output
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp_path = tmp.name

        try:
            if self._platform == "darwin":
                result = await self._synthesize_macos(text, voice, rate, tmp_path)
            elif self._platform == "linux":
                result = await self._synthesize_linux(text, voice, rate, pitch, tmp_path)
            elif self._platform == "windows":
                result = await self._synthesize_windows(text, voice, tmp_path)
            else:
                result = SynthesisResult(
                    success=False,
                    error=f"Unsupported platform: {self._platform}"
                )

            if result.success and os.path.exists(tmp_path):
                with open(tmp_path, "rb") as f:
                    result.audio_data = f.read()
                result.format = "wav"

            return result

        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)

    async def _synthesize_macos(
        self, text: str, voice: Optional[str], rate: str, output_path: str
    ) -> SynthesisResult:
        """Synthesize using macOS `say` command."""
        cmd = ["say", "-o", output_path]
        if voice:
            cmd.extend(["-v", voice])

        # Parse rate for macOS (words per minute, default 175)
        rate_mult = self._parse_rate(rate)
        wpm = int(175 * rate_mult)
        cmd.extend(["-r", str(wpm)])

        cmd.append(text)

        try:
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            _, stderr = await asyncio.wait_for(proc.communicate(), timeout=60)

            if proc.returncode != 0:
                return SynthesisResult(
                    success=False,
                    error=f"say command failed: {stderr.decode()}"
                )

            return SynthesisResult(success=True, metadata={"engine": "system", "platform": "macos"})
        except asyncio.TimeoutError:
            return SynthesisResult(success=False, error="Synthesis timed out")
        except Exception as e:
            return SynthesisResult(success=False, error=f"macOS TTS failed: {str(e)}")

    async def _synthesize_linux(
        self, text: str, voice: Optional[str], rate: str, pitch: str, output_path: str
    ) -> SynthesisResult:
        """Synthesize using Linux espeak."""
        cmd = [self._command, "-w", output_path]
        if voice:
            cmd.extend(["-v", voice])

        # Parse rate for espeak (words per minute, default 175)
        rate_mult = self._parse_rate(rate)
        wpm = int(175 * rate_mult)
        cmd.extend(["-s", str(wpm)])

        # Parse pitch for espeak (0-99, default 50)
        pitch_hz = self._parse_pitch(pitch)
        pitch_val = max(0, min(99, int(50 + pitch_hz / 2)))
        cmd.extend(["-p", str(pitch_val)])

        cmd.append(text)

        try:
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            _, stderr = await asyncio.wait_for(proc.communicate(), timeout=60)

            if proc.returncode != 0:
                return SynthesisResult(
                    success=False,
                    error=f"espeak failed: {stderr.decode()}"
                )

            return SynthesisResult(success=True, metadata={"engine": "system", "platform": "linux"})
        except asyncio.TimeoutError:
            return SynthesisResult(success=False, error="Synthesis timed out")
        except Exception as e:
            return SynthesisResult(success=False, error=f"Linux TTS failed: {str(e)}")

    async def _synthesize_windows(
        self, text: str, voice: Optional[str], output_path: str
    ) -> SynthesisResult:
        """Synthesize using Windows PowerShell SAPI."""
        ps_script = f'''
Add-Type -AssemblyName System.Speech
$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
$synth.SetOutputToWaveFile("{output_path}")
'''
        if voice:
            ps_script += f'$synth.SelectVoice("{voice}")\n'
        ps_script += f'$synth.Speak("{text.replace(chr(34), chr(34)+chr(34))}")\n'
        ps_script += '$synth.Dispose()'

        try:
            proc = await asyncio.create_subprocess_exec(
                "powershell", "-NoProfile", "-Command", ps_script,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            _, stderr = await asyncio.wait_for(proc.communicate(), timeout=60)

            if proc.returncode != 0:
                return SynthesisResult(
                    success=False,
                    error=f"PowerShell SAPI failed: {stderr.decode()}"
                )

            return SynthesisResult(success=True, metadata={"engine": "system", "platform": "windows"})
        except asyncio.TimeoutError:
            return SynthesisResult(success=False, error="Synthesis timed out")
        except Exception as e:
            return SynthesisResult(success=False, error=f"Windows TTS failed: {str(e)}")

    async def list_voices(self) -> List[Dict[str, str]]:
        """List available system voices."""
        voices = []

        if self._platform == "darwin":
            try:
                proc = await asyncio.create_subprocess_exec(
                    "say", "-v", "?",
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                stdout, _ = await proc.communicate()
                for line in stdout.decode().strip().split("\n"):
                    if line.strip():
                        parts = line.strip().split(None, 2)
                        if len(parts) >= 2:
                            voices.append({
                                "name": parts[0],
                                "id": parts[0],
                                "language": parts[1] if len(parts) > 1 else "",
                                "language_code": parts[1].split("_")[0] if len(parts) > 1 else "",
                                "gender": "",
                                "region": "",
                            })
            except Exception:
                pass

        elif self._platform == "linux" and self._command:
            try:
                proc = await asyncio.create_subprocess_exec(
                    self._command, "--voices",
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                stdout, _ = await proc.communicate()
                for line in stdout.decode().strip().split("\n"):
                    if line.strip() and not line.startswith(" "):
                        parts = line.strip().split()
                        if len(parts) >= 4:
                            voices.append({
                                "name": " ".join(parts[4:]),
                                "id": parts[1],
                                "language": parts[3],
                                "language_code": parts[3].split("_")[0],
                                "gender": parts[2] if len(parts) > 2 else "",
                                "region": "",
                            })
            except Exception:
                pass

        elif self._platform == "windows":
            try:
                ps_script = '''
Add-Type -AssemblyName System.Speech
$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
$synth.GetInstalledVoices() | ForEach-Object { $_.VoiceInfo.Name + "|" + $_.VoiceInfo.Culture.Name }
$synth.Dispose()
'''
                proc = await asyncio.create_subprocess_exec(
                    "powershell", "-NoProfile", "-Command", ps_script,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                stdout, _ = await proc.communicate()
                for line in stdout.decode().strip().split("\n"):
                    if "|" in line:
                        name, lang = line.strip().split("|", 1)
                        voices.append({
                            "name": name,
                            "id": name,
                            "language": lang,
                            "language_code": lang.split("-")[0] if "-" in lang else lang,
                            "gender": "",
                            "region": lang.split("-")[1] if "-" in lang else "",
                        })
            except Exception:
                pass

        return voices
