"""
VoiceForge Studio - Lightweight Local Text-to-Speech Studio

A pure Python TTS toolkit with multi-engine support, Web UI, and CLI.
Supports Edge TTS, pyttsx3, and system native TTS engines.
"""

import argparse
import os
import sys
import json
import asyncio
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from engines.factory import TTSEngineFactory
from engines.base import TTSEngine, SynthesisResult
from engines.text_splitter import TextSplitter
from engines.ssml_parser import SSMLParser
from engines.audio_converter import AudioConverter


def create_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="voiceforge",
        description="🎙️ VoiceForge Studio - Lightweight Local Text-to-Speech Studio",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  voiceforge speak "Hello World" -o output.mp3
  voiceforge speak -f input.txt -o output.wav --engine edge --voice zh-CN-XiaoxiaoNeural
  voiceforge speak "你好世界" -o out.mp3 --rate +20% --pitch +10Hz
  voiceforge voices --engine edge
  voiceforge serve --port 8080
  voiceforge batch -f texts.json -o ./output_dir/
        """
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # speak command
    speak_parser = subparsers.add_parser("speak", help="Synthesize text to speech")
    speak_parser.add_argument("text", nargs="?", help="Text to synthesize")
    speak_parser.add_argument("-f", "--file", help="Read text from file")
    speak_parser.add_argument("-o", "--output", required=True, help="Output audio file path")
    speak_parser.add_argument("--engine", default="edge",
                              choices=["edge", "pyttsx3", "system"],
                              help="TTS engine to use (default: edge)")
    speak_parser.add_argument("--voice", help="Voice name/ID")
    speak_parser.add_argument("--rate", default="+0%",
                              help="Speech rate adjustment (e.g., +20%%, -10%%)")
    speak_parser.add_argument("--pitch", default="+0Hz",
                              help="Pitch adjustment (e.g., +10Hz, -5Hz)")
    speak_parser.add_argument("--volume", type=float, default=1.0,
                              help="Volume level 0.0-1.0 (default: 1.0)")
    speak_parser.add_argument("--format", default="mp3",
                              choices=["mp3", "wav", "ogg"],
                              help="Output audio format (default: mp3)")
    speak_parser.add_argument("--ssml", action="store_true",
                              help="Interpret input as SSML")
    speak_parser.add_argument("--split", type=int, default=0,
                              help="Split long text into chunks of N characters (0=auto)")

    # voices command
    voices_parser = subparsers.add_parser("voices", help="List available voices")
    voices_parser.add_argument("--engine", default="edge",
                               choices=["edge", "pyttsx3", "system"],
                               help="TTS engine (default: edge)")
    voices_parser.add_argument("--lang", help="Filter by language code (e.g., zh, en)")
    voices_parser.add_argument("--json", action="store_true",
                               help="Output as JSON")

    # serve command
    serve_parser = subparsers.add_parser("serve", help="Start Web UI server")
    serve_parser.add_argument("--host", default="127.0.0.1", help="Host (default: 127.0.0.1)")
    serve_parser.add_argument("--port", type=int, default=5678, help="Port (default: 5678)")
    serve_parser.add_argument("--debug", action="store_true", help="Debug mode")

    # batch command
    batch_parser = subparsers.add_parser("batch", help="Batch synthesis from JSON file")
    batch_parser.add_argument("-f", "--file", required=True,
                              help="JSON file with texts array")
    batch_parser.add_argument("-o", "--output", required=True,
                              help="Output directory")
    batch_parser.add_argument("--engine", default="edge",
                              choices=["edge", "pyttsx3", "system"],
                              help="TTS engine (default: edge)")
    batch_parser.add_argument("--voice", help="Voice name/ID")
    batch_parser.add_argument("--format", default="mp3",
                              choices=["mp3", "wav", "ogg"],
                              help="Output audio format (default: mp3)")
    batch_parser.add_argument("--concurrency", type=int, default=3,
                              help="Max concurrent tasks (default: 3)")

    # info command
    info_parser = subparsers.add_parser("info", help="Show system info")
    info_parser.add_argument("--json", action="store_true", help="Output as JSON")

    return parser


async def cmd_speak(args):
    """Execute speak command."""
    # Get text
    text = args.text
    if args.file:
        with open(args.file, "r", encoding="utf-8") as f:
            text = f.read()
    if not text:
        print("❌ Error: No text provided. Use text argument or -f flag.")
        sys.exit(1)

    # Parse SSML if needed
    if args.ssml:
        parser = SSMLParser()
        segments = parser.parse(text)
    else:
        segments = [{"text": text}]

    # Create engine
    engine = TTSEngineFactory.create(args.engine)

    # Prepare output
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Adjust format extension
    if output_path.suffix.lower() not in [".mp3", ".wav", ".ogg", ".m4a"]:
        output_path = output_path.with_suffix(f".{args.format}")

    print(f"🎙️ VoiceForge Studio v1.0.0")
    print(f"📝 Engine: {args.engine}")
    print(f"🔊 Voice: {args.voice or 'default'}")
    print(f"📁 Output: {output_path}")
    print(f"📏 Text length: {len(text)} chars")

    # Synthesize
    for i, seg in enumerate(segments):
        seg_text = seg.get("text", "")
        seg_rate = seg.get("rate", args.rate)
        seg_pitch = seg.get("pitch", args.pitch)
        seg_voice = seg.get("voice", args.voice)

        if not seg_text.strip():
            continue

        print(f"⏳ Synthesizing segment {i + 1}/{len(segments)}...")

        result = await engine.synthesize(
            text=seg_text,
            voice=seg_voice,
            rate=seg_rate,
            pitch=seg_pitch,
            volume=args.volume,
            output_format=args.format
        )

        if result.success:
            # Convert format if needed
            if args.format != result.format:
                converter = AudioConverter()
                result.audio_data = converter.convert(
                    result.audio_data,
                    from_format=result.format,
                    to_format=args.format
                )
                result.format = args.format

            # Write output
            mode = "wb" if i == 0 else "ab"
            with open(output_path, mode) as f:
                f.write(result.audio_data)
            print(f"  ✅ Segment {i + 1} done ({len(result.audio_data)} bytes)")
        else:
            print(f"  ❌ Segment {i + 1} failed: {result.error}")
            sys.exit(1)

    file_size = output_path.stat().st_size
    print(f"🎉 Synthesis complete! Output: {output_path} ({file_size:,} bytes)")


async def cmd_voices(args):
    """List available voices."""
    engine = TTSEngineFactory.create(args.engine)
    voices = await engine.list_voices()

    if args.lang:
        voices = [v for v in voices if args.lang.lower() in v.get("language", "").lower()]

    if args.json:
        print(json.dumps(voices, indent=2, ensure_ascii=False))
    else:
        print(f"🎙️ Available voices for {args.engine} engine ({len(voices)} total):\n")
        print(f"{'Name':<45} {'Language':<15} {'Gender':<10}")
        print("-" * 70)
        for v in voices:
            name = v.get("name", "Unknown")[:44]
            lang = v.get("language", "N/A")[:14]
            gender = v.get("gender", "N/A")[:9]
            print(f"{name:<45} {lang:<15} {gender:<10}")


async def cmd_serve(args):
    """Start Web UI server."""
    try:
        from web.app import create_app
    except ImportError:
        print("❌ Web UI dependencies not installed. Run: pip install flask")
        sys.exit(1)

    app = create_app()
    print(f"🎙️ VoiceForge Studio Web UI")
    print(f"🌐 Server: http://{args.host}:{args.port}")
    print(f"📖 Open in browser to start using VoiceForge Studio")
    app.run(host=args.host, port=args.port, debug=args.debug)


async def cmd_batch(args):
    """Batch synthesis."""
    with open(args.file, "r", encoding="utf-8") as f:
        data = json.load(f)

    texts = data if isinstance(data, list) else data.get("texts", [])
    if not texts:
        print("❌ No texts found in input file.")
        sys.exit(1)

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    engine = TTSEngineFactory.create(args.engine)
    semaphore = asyncio.Semaphore(args.concurrency)

    print(f"🎙️ VoiceForge Studio - Batch Mode")
    print(f"📝 Engine: {args.engine}")
    print(f"📋 Total texts: {len(texts)}")
    print(f"📁 Output dir: {output_dir}")
    print(f"⚡ Concurrency: {args.concurrency}")

    async def process_item(index, item):
        async with semaphore:
            if isinstance(item, str):
                text, name = item, f"item_{index:04d}"
            elif isinstance(item, dict):
                text = item.get("text", "")
                name = item.get("name", f"item_{index:04d}")
            else:
                return index, False, "Invalid item format"

            if not text.strip():
                return index, False, "Empty text"

            output_path = output_dir / f"{name}.{args.format}"
            try:
                result = await engine.synthesize(
                    text=text,
                    voice=args.voice,
                    output_format=args.format
                )
                if result.success:
                    with open(output_path, "wb") as f:
                        f.write(result.audio_data)
                    return index, True, str(output_path)
                return index, False, result.error
            except Exception as e:
                return index, False, str(e)

    tasks = [process_item(i, item) for i, item in enumerate(texts)]
    results = await asyncio.gather(*tasks)

    success = sum(1 for _, ok, _ in results if ok)
    failed = len(results) - success

    print(f"\n🎉 Batch complete! Success: {success}, Failed: {failed}")
    for idx, ok, msg in results:
        if not ok:
            print(f"  ❌ Item {idx}: {msg}")


async def cmd_info(args):
    """Show system info."""
    import platform

    info = {
        "version": "1.0.0",
        "python": platform.python_version(),
        "platform": platform.system(),
        "architecture": platform.machine(),
        "engines": {}
    }

    for engine_name in ["edge", "pyttsx3", "system"]:
        try:
            engine = TTSEngineFactory.create(engine_name)
            voices = await engine.list_voices()
            info["engines"][engine_name] = {
                "available": True,
                "voices_count": len(voices)
            }
        except Exception as e:
            info["engines"][engine_name] = {
                "available": False,
                "error": str(e)
            }

    if args.json:
        print(json.dumps(info, indent=2, ensure_ascii=False))
    else:
        print("🎙️ VoiceForge Studio - System Info")
        print(f"   Version: {info['version']}")
        print(f"   Python: {info['python']}")
        print(f"   Platform: {info['platform']} ({info['architecture']})")
        print(f"\n   TTS Engines:")
        for name, data in info["engines"].items():
            status = "✅" if data["available"] else "❌"
            voices = data.get("voices_count", 0)
            print(f"   {status} {name}: {voices} voices" if data["available"]
                  else f"   {status} {name}: {data.get('error', 'Not available')}")


def main():
    """Main entry point."""
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    cmd_map = {
        "speak": cmd_speak,
        "voices": cmd_voices,
        "serve": cmd_serve,
        "batch": cmd_batch,
        "info": cmd_info,
    }

    handler = cmd_map.get(args.command)
    if handler:
        asyncio.run(handler(args))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
