"""
TTS Engine Factory - Creates appropriate engine instances.
"""

from typing import Optional
from .base import TTSEngine


class TTSEngineFactory:
    """Factory for creating TTS engine instances."""

    _engines = {}

    @classmethod
    def register(cls, name: str, engine_class):
        """Register a TTS engine.

        Args:
            name: Engine identifier
            engine_class: Engine class
        """
        cls._engines[name.lower()] = engine_class

    @classmethod
    def create(cls, name: str) -> TTSEngine:
        """Create a TTS engine instance.

        Args:
            name: Engine name (edge, pyttsx3, system)

        Returns:
            TTSEngine instance

        Raises:
            ValueError: If engine name is unknown
            ImportError: If engine dependencies are not installed
        """
        name = name.lower()
        if name not in cls._engines:
            # Lazy import to avoid loading all engines
            cls._lazy_register()

        if name not in cls._engines:
            raise ValueError(
                f"Unknown engine: {name}. Available: {list(cls._engines.keys())}"
            )

        return cls._engines[name]()

    @classmethod
    def _lazy_register(cls):
        """Lazily register all available engines."""
        try:
            from .edge_engine import EdgeTTSEngine
            cls.register("edge", EdgeTTSEngine)
        except ImportError:
            pass

        try:
            from .pyttsx3_engine import Pyttsx3TTSEngine
            cls.register("pyttsx3", Pyttsx3TTSEngine)
        except ImportError:
            pass

        try:
            from .system_engine import SystemTTSEngine
            cls.register("system", SystemTTSEngine)
        except ImportError:
            pass

    @classmethod
    def available_engines(cls) -> list:
        """List all registered engine names."""
        cls._lazy_register()
        return list(cls._engines.keys())
