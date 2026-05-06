"""
SSML Parser - Simple SSML markup parser for TTS control.

Supports a subset of SSML tags for controlling speech synthesis:
- <speak>: Root element
- <voice>: Voice selection
- <prosody>: Rate, pitch, volume control
- <break>: Pauses
- <emphasis>: Emphasis level
- <say-as>: Interpretation hints
- <phoneme>: Phonetic pronunciation
"""

import re
import xml.etree.ElementTree as ET
from typing import List, Dict, Optional


class SSMLParser:
    """Simple SSML parser for TTS control.

    Parses SSML markup and extracts synthesis parameters
    for each text segment.
    """

    # Supported SSML tags
    SUPPORTED_TAGS = {"speak", "voice", "prosody", "break", "emphasis", "say-as", "p", "s"}

    def parse(self, ssml_text: str) -> List[Dict]:
        """Parse SSML text into synthesis segments.

        Args:
            ssml_text: SSML markup text

        Returns:
            List of segment dictionaries with text and parameters
        """
        ssml_text = ssml_text.strip()

        # Wrap in speak tag if not present
        if not ssml_text.startswith("<speak"):
            ssml_text = f"<speak>{ssml_text}</speak>"

        try:
            root = ET.fromstring(ssml_text)
        except ET.ParseError as e:
            # If XML parsing fails, return as plain text
            plain_text = re.sub(r'<[^>]+>', '', ssml_text)
            return [{"text": plain_text.strip()}]

        segments = []
        self._parse_element(root, {}, segments)
        return segments

    def _parse_element(
        self,
        element: ET.Element,
        params: Dict,
        segments: List[Dict]
    ):
        """Recursively parse XML element and its children.

        Args:
            element: XML element
            params: Current synthesis parameters
            segments: Output segment list
        """
        tag = element.tag.lower() if isinstance(element.tag, str) else ""

        # Update params based on tag
        current_params = dict(params)

        if tag == "voice":
            current_params["voice"] = element.get("name", element.get("xml:lang", ""))

        elif tag == "prosody":
            rate = element.get("rate")
            if rate:
                current_params["rate"] = self._parse_ssml_rate(rate)
            pitch = element.get("pitch")
            if pitch:
                current_params["pitch"] = self._parse_ssml_pitch(pitch)
            volume = element.get("volume")
            if volume:
                current_params["volume"] = self._parse_ssml_volume(volume)

        elif tag == "break":
            time_str = element.get("time", "500ms")
            pause_ms = self._parse_time(time_str)
            # Add pause as silence text
            segments.append({
                "text": " ",
                "pause_ms": pause_ms,
                **current_params
            })
            return  # No children to process

        elif tag == "emphasis":
            level = element.get("level", "moderate")
            if level == "strong":
                current_params["rate"] = current_params.get("rate", "+0%").replace("+0%", "+5%")
            elif level == "reduced":
                current_params["rate"] = current_params.get("rate", "+0%").replace("+0%", "-10%")

        elif tag == "say-as":
            # Just pass through the text content
            pass

        # Process text content
        if element.text and element.text.strip():
            segments.append({
                "text": element.text.strip(),
                **current_params
            })

        # Process child elements
        for child in element:
            self._parse_element(child, current_params, segments)

            # Handle tail text (text after closing tag)
            if child.tail and child.tail.strip():
                segments.append({
                    "text": child.tail.strip(),
                    **current_params
                })

    @staticmethod
    def _parse_ssml_rate(rate: str) -> str:
        """Parse SSML rate attribute.

        Args:
            rate: Rate value (e.g., "fast", "slow", "+20%", "80%")

        Returns:
            Rate string compatible with TTS engines
        """
        rate = rate.strip().lower()

        # Named rates
        rate_map = {
            "x-slow": "-50%",
            "slow": "-20%",
            "medium": "+0%",
            "default": "+0%",
            "fast": "+30%",
            "x-fast": "+60%",
        }

        if rate in rate_map:
            return rate_map[rate]

        # Percentage
        if rate.endswith("%"):
            try:
                val = float(rate[:-1])
                return f"{val:+.0f}%"
            except ValueError:
                return "+0%"

        # Multiplier (e.g., "1.5")
        try:
            mult = float(rate)
            return f"{(mult - 1) * 100:+.0f}%"
        except ValueError:
            return "+0%"

    @staticmethod
    def _parse_ssml_pitch(pitch: str) -> str:
        """Parse SSML pitch attribute."""
        pitch = pitch.strip().lower()

        pitch_map = {
            "x-low": "-20Hz",
            "low": "-10Hz",
            "medium": "+0Hz",
            "default": "+0Hz",
            "high": "+10Hz",
            "x-high": "+20Hz",
        }

        if pitch in pitch_map:
            return pitch_map[pitch]

        # Hz value
        if pitch.endswith("hz"):
            try:
                return f"{float(pitch[:-2]):+.0f}Hz"
            except ValueError:
                return "+0Hz"

        # Percentage
        if pitch.endswith("%"):
            try:
                val = float(pitch[:-1])
                return f"{val / 5:+.0f}Hz"  # Approximate % to Hz
            except ValueError:
                return "+0Hz"

        # Semitone
        try:
            st = float(pitch)
            return f"{st * 2:+.0f}Hz"  # Approximate semitone to Hz
        except ValueError:
            return "+0Hz"

    @staticmethod
    def _parse_ssml_volume(volume: str) -> float:
        """Parse SSML volume attribute to 0.0-1.0 range."""
        volume = volume.strip().lower()

        volume_map = {
            "silent": 0.0,
            "x-soft": 0.2,
            "soft": 0.4,
            "medium": 0.7,
            "default": 1.0,
            "loud": 0.9,
            "x-loud": 1.0,
        }

        if volume in volume_map:
            return volume_map[volume]

        # Percentage
        if volume.endswith("%"):
            try:
                return max(0.0, min(1.0, float(volume[:-1]) / 100.0))
            except ValueError:
                return 1.0

        return 1.0

    @staticmethod
    def _parse_time(time_str: str) -> int:
        """Parse SSML time attribute to milliseconds.

        Args:
            time_str: Time value (e.g., "500ms", "1s", "200ms")

        Returns:
            Time in milliseconds
        """
        time_str = time_str.strip().lower()

        if time_str.endswith("ms"):
            try:
                return int(float(time_str[:-2]))
            except ValueError:
                return 500
        elif time_str.endswith("s"):
            try:
                return int(float(time_str[:-1]) * 1000)
            except ValueError:
                return 500

        return 500

    @staticmethod
    def strip_ssml(text: str) -> str:
        """Remove all SSML tags and return plain text.

        Args:
            text: SSML or plain text

        Returns:
            Plain text without tags
        """
        return re.sub(r'<[^>]+>', '', text).strip()
