"""
VoiceForge Studio - Test Suite.

Comprehensive tests for all TTS engines, text splitter, SSML parser, and audio converter.
"""

import asyncio
import io
import json
import os
import sys
import unittest
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from engines.base import TTSEngine, SynthesisResult
from engines.text_splitter import TextSplitter
from engines.ssml_parser import SSMLParser
from engines.audio_converter import AudioConverter
from engines.factory import TTSEngineFactory


class TestTextSplitter(unittest.TestCase):
    """Test TextSplitter functionality."""

    def setUp(self):
        self.splitter = TextSplitter(max_chars=100, respect_sentences=True)

    def test_short_text_no_split(self):
        """Short text should not be split."""
        text = "Hello world"
        result = self.splitter.split(text)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0], text)

    def test_long_text_split(self):
        """Long text should be split into chunks."""
        text = "This is sentence one. " * 20
        result = self.splitter.split(text)
        self.assertTrue(len(result) > 1)
        for chunk in result:
            self.assertLessEqual(len(chunk), 100)

    def test_paragraph_split(self):
        """Text should be split at paragraph boundaries."""
        text = "First paragraph.\n\nSecond paragraph.\n\nThird paragraph."
        result = self.splitter.split(text)
        self.assertTrue(len(result) >= 1)

    def test_empty_text(self):
        """Empty text should return empty list."""
        result = self.splitter.split("")
        self.assertEqual(result, [])

    def test_chinese_text_split(self):
        """Chinese text should be split correctly."""
        text = "这是第一句话。这是第二句话。" * 30
        result = self.splitter.split(text)
        self.assertTrue(len(result) > 1)

    def test_estimate_duration(self):
        """Duration estimation should be reasonable."""
        text = "Hello world"
        duration = TextSplitter.estimate_duration(text)
        self.assertGreater(duration, 0)
        self.assertLess(duration, 10)

    def test_custom_max_chars(self):
        """Custom max_chars should be respected."""
        splitter = TextSplitter(max_chars=50)
        text = "A" * 200
        result = splitter.split(text)
        for chunk in result:
            self.assertLessEqual(len(chunk), 50)


class TestSSMLParser(unittest.TestCase):
    """Test SSML parser functionality."""

    def setUp(self):
        self.parser = SSMLParser()

    def test_plain_text(self):
        """Plain text should be returned as single segment."""
        result = self.parser.parse("Hello world")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["text"], "Hello world")

    def test_speak_tag(self):
        """Speak tag should be handled."""
        result = self.parser.parse("<speak>Hello world</speak>")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["text"], "Hello world")

    def test_voice_tag(self):
        """Voice tag should set voice parameter."""
        result = self.parser.parse(
            '<speak><voice name="test-voice">Hello</voice></speak>'
        )
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].get("voice"), "test-voice")

    def test_prosody_rate(self):
        """Prosody rate should be parsed."""
        result = self.parser.parse(
            '<speak><prosody rate="fast">Hello</prosody></speak>'
        )
        self.assertEqual(len(result), 1)
        self.assertIn("rate", result[0])

    def test_prosody_pitch(self):
        """Prosody pitch should be parsed."""
        result = self.parser.parse(
            '<speak><prosody pitch="high">Hello</prosody></speak>'
        )
        self.assertEqual(len(result), 1)
        self.assertIn("pitch", result[0])

    def test_multiple_segments(self):
        """Multiple text segments should be extracted."""
        result = self.parser.parse(
            '<speak>Hello <break time="500ms"/> world</speak>'
        )
        self.assertTrue(len(result) >= 2)

    def test_strip_ssml(self):
        """strip_ssml should remove all tags."""
        text = '<speak><voice name="x">Hello</voice> world</speak>'
        result = SSMLParser.strip_ssml(text)
        self.assertEqual(result, "Hello world")

    def test_invalid_xml_fallback(self):
        """Invalid XML should fall back to plain text."""
        result = self.parser.parse("<invalid>unclosed tag")
        self.assertTrue(len(result) >= 1)


class TestAudioConverter(unittest.TestCase):
    """Test audio converter functionality."""

    def setUp(self):
        self.converter = AudioConverter()

    def test_supported_formats(self):
        """Should list supported formats."""
        self.assertIn("wav", AudioConverter.SUPPORTED_FORMATS)
        self.assertIn("mp3", AudioConverter.SUPPORTED_FORMATS)
        self.assertIn("ogg", AudioConverter.SUPPORTED_FORMATS)

    def test_same_format_no_conversion(self):
        """Same format should return original data."""
        data = b"fake_audio_data"
        result = self.converter.convert(data, "wav", "wav")
        self.assertEqual(result, data)

    def test_unsupported_format_raises(self):
        """Unsupported format should raise ValueError."""
        with self.assertRaises(ValueError):
            self.converter.convert(b"data", "wav", "xyz")

    def test_create_silent_wav(self):
        """Should create valid silent WAV."""
        wav_data = AudioConverter._create_silent_wav(0.1)
        self.assertTrue(len(wav_data) > 0)
        # WAV header starts with "RIFF"
        self.assertTrue(wav_data[:4] == b"RIFF")

    def test_get_audio_info_wav(self):
        """Should extract WAV info."""
        wav_data = AudioConverter._create_silent_wav(0.1)
        info = AudioConverter.get_audio_info(wav_data, "wav")
        self.assertEqual(info["format"], "wav")
        self.assertIn("duration", info)
        self.assertGreater(info["duration"], 0)


class TestTTSEngineFactory(unittest.TestCase):
    """Test TTS engine factory."""

    def test_available_engines(self):
        """Should list available engines."""
        engines = TTSEngineFactory.available_engines()
        self.assertIsInstance(engines, list)

    def test_create_edge_engine(self):
        """Should create Edge TTS engine."""
        try:
            engine = TTSEngineFactory.create("edge")
            self.assertEqual(engine.engine_name, "edge")
        except ImportError:
            self.skipTest("edge-tts not installed")

    def test_create_unknown_engine_raises(self):
        """Unknown engine should raise ValueError."""
        with self.assertRaises(ValueError):
            TTSEngineFactory.create("nonexistent")


class TestSynthesisResult(unittest.TestCase):
    """Test SynthesisResult dataclass."""

    def test_default_values(self):
        """Default values should be correct."""
        result = SynthesisResult()
        self.assertFalse(result.success)
        self.assertEqual(result.audio_data, b"")
        self.assertEqual(result.format, "mp3")
        self.assertIsNone(result.error)

    def test_success_result(self):
        """Success result should work."""
        result = SynthesisResult(
            success=True,
            audio_data=b"audio",
            format="wav",
            duration=2.5,
        )
        self.assertTrue(result.success)
        self.assertEqual(len(result.audio_data), 5)


class TestWebAPI(unittest.TestCase):
    """Test Web API endpoints (requires Flask)."""

    @classmethod
    def setUpClass(cls):
        try:
            from web.app import create_app
            cls.app = create_app()
            cls.client = cls.app.test_client()
            cls.has_flask = True
        except ImportError:
            cls.has_flask = False

    def setUp(self):
        if not self.has_flask:
            self.skipTest("Flask not installed")

    def test_index_page(self):
        """Index page should load."""
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)

    def test_api_info(self):
        """Info API should return JSON."""
        resp = self.client.get("/api/info")
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertIn("version", data)
        self.assertIn("engines", data)

    def test_api_synthesize_no_text(self):
        """Synthesize without text should return error."""
        resp = self.client.post("/api/synthesize",
                                json={"text": ""},
                                content_type="application/json")
        self.assertEqual(resp.status_code, 400)

    def test_api_voices(self):
        """Voices API should return list."""
        resp = self.client.get("/api/voices?engine=edge")
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertIn("voices", data)
        self.assertIn("count", data)


if __name__ == "__main__":
    unittest.main(verbosity=2)
