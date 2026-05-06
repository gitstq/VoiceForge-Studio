"""
VoiceForge Studio - Lightweight Local Text-to-Speech Studio

A pure Python TTS toolkit with multi-engine support, Web UI, and CLI.
Supports Edge TTS, pyttsx3, and system native TTS engines.

Usage:
    # Install
    pip install -r requirements.txt

    # CLI
    python -m src.cli speak "Hello World" -o output.mp3
    python -m src.cli voices --engine edge
    python -m src.cli serve --port 8080

    # Entry point (after pip install)
    voiceforge speak "Hello World" -o output.mp3
"""

from setuptools import setup, find_packages

setup(
    name="voiceforge-studio",
    version="1.0.0",
    description="🎙️ Lightweight Local Text-to-Speech Studio",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    author="VoiceForge Team",
    license="MIT",
    python_requires=">=3.8",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "edge-tts>=6.1.0",
    ],
    extras_require={
        "web": ["flask>=2.3.0"],
        "offline": ["pyttsx3>=2.90"],
        "audio": ["pydub>=0.25.1"],
        "dev": [
            "pytest>=7.0",
            "pytest-asyncio>=0.21",
        ],
        "all": [
            "flask>=2.3.0",
            "pyttsx3>=2.90",
            "pydub>=0.25.1",
        ],
    },
    entry_points={
        "console_scripts": [
            "voiceforge=cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Multimedia :: Sound/Audio :: Speech",
    ],
)
