"""
VoiceForge Studio - Flask Web Application.

Provides a web-based UI for text-to-speech synthesis.
"""

import asyncio
import io
import json
import os
import sys
import tempfile
from pathlib import Path

from flask import Flask, render_template, request, jsonify, send_file, send_from_directory

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from engines.factory import TTSEngineFactory
from engines.text_splitter import TextSplitter
from engines.ssml_parser import SSMLParser
from engines.audio_converter import AudioConverter


def create_app():
    """Create and configure Flask application."""
    app = Flask(
        __name__,
        template_folder=str(Path(__file__).parent / "templates"),
        static_folder=str(Path(__file__).parent / "static"),
    )

    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16MB max
    app.config["OUTPUT_DIR"] = os.path.join(os.path.dirname(__file__), "..", "..", "output")
    os.makedirs(app.config["OUTPUT_DIR"], exist_ok=True)

    # Routes
    @app.route("/")
    def index():
        """Render main page."""
        return render_template("index.html")

    @app.route("/api/info")
    def api_info():
        """Get system information."""
        engines = {}
        for name in ["edge", "pyttsx3", "system"]:
            try:
                engine = TTSEngineFactory.create(name)
                voices = asyncio.run(engine.list_voices())
                engines[name] = {
                    "available": True,
                    "voices_count": len(voices),
                    "voices": voices[:50],  # Limit for performance
                }
            except Exception as e:
                engines[name] = {"available": False, "error": str(e)}

        return jsonify({
            "version": "1.0.0",
            "engines": engines,
        })

    @app.route("/api/voices")
    def api_voices():
        """List available voices for an engine."""
        engine_name = request.args.get("engine", "edge")
        lang = request.args.get("lang", "")

        try:
            engine = TTSEngineFactory.create(engine_name)
            voices = asyncio.run(engine.list_voices())

            if lang:
                voices = [v for v in voices if lang.lower() in v.get("language", "").lower()]

            return jsonify({"success": True, "voices": voices, "count": len(voices)})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 400

    @app.route("/api/synthesize", methods=["POST"])
    def api_synthesize():
        """Synthesize text to speech."""
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "error": "No data provided"}), 400

        text = data.get("text", "").strip()
        if not text:
            return jsonify({"success": False, "error": "Empty text"}), 400

        engine_name = data.get("engine", "edge")
        voice = data.get("voice", "")
        rate = data.get("rate", "+0%")
        pitch = data.get("pitch", "+0Hz")
        volume = float(data.get("volume", 1.0))
        output_format = data.get("format", "mp3")
        use_ssml = data.get("ssml", False)

        try:
            engine = TTSEngineFactory.create(engine_name)

            if use_ssml:
                parser = SSMLParser()
                segments = parser.parse(text)
            else:
                segments = [{"text": text}]

            # Collect all audio
            all_audio = io.BytesIO()

            for i, seg in enumerate(segments):
                seg_text = seg.get("text", "")
                if not seg_text.strip():
                    continue

                result = asyncio.run(engine.synthesize(
                    text=seg_text,
                    voice=seg.get("voice", voice) or voice,
                    rate=seg.get("rate", rate) or rate,
                    pitch=seg.get("pitch", pitch) or pitch,
                    volume=volume,
                    output_format=output_format,
                ))

                if result.success:
                    if output_format != result.format:
                        converter = AudioConverter()
                        result.audio_data = converter.convert(
                            result.audio_data, result.format, output_format
                        )
                    all_audio.write(result.audio_data)
                else:
                    return jsonify({
                        "success": False,
                        "error": f"Segment {i + 1} failed: {result.error}"
                    }), 500

            audio_data = all_audio.getvalue()

            if not audio_data:
                return jsonify({"success": False, "error": "No audio generated"}), 500

            # Save to file
            filename = f"synthesis_{hash(text) % 100000:06d}.{output_format}"
            output_path = os.path.join(app.config["OUTPUT_DIR"], filename)
            with open(output_path, "wb") as f:
                f.write(audio_data)

            return jsonify({
                "success": True,
                "filename": filename,
                "size": len(audio_data),
                "format": output_format,
                "download_url": f"/api/download/{filename}",
            })

        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500

    @app.route("/api/download/<filename>")
    def api_download(filename):
        """Download synthesized audio file."""
        output_dir = app.config["OUTPUT_DIR"]
        return send_from_directory(output_dir, filename, as_attachment=True)

    @app.route("/api/batch", methods=["POST"])
    def api_batch():
        """Batch synthesis."""
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "error": "No data provided"}), 400

        texts = data.get("texts", [])
        if not texts:
            return jsonify({"success": False, "error": "No texts provided"}), 400

        engine_name = data.get("engine", "edge")
        voice = data.get("voice", "")
        output_format = data.get("format", "mp3")

        try:
            engine = TTSEngineFactory.create(engine_name)
            results = []

            for i, item in enumerate(texts):
                if isinstance(item, str):
                    text, name = item, f"item_{i:04d}"
                else:
                    text = item.get("text", "")
                    name = item.get("name", f"item_{i:04d}")

                if not text.strip():
                    results.append({"name": name, "success": False, "error": "Empty text"})
                    continue

                result = asyncio.run(engine.synthesize(
                    text=text,
                    voice=voice,
                    output_format=output_format,
                ))

                if result.success:
                    filename = f"{name}.{output_format}"
                    output_path = os.path.join(app.config["OUTPUT_DIR"], filename)
                    with open(output_path, "wb") as f:
                        f.write(result.audio_data)
                    results.append({
                        "name": name,
                        "success": True,
                        "filename": filename,
                        "size": len(result.audio_data),
                    })
                else:
                    results.append({
                        "name": name,
                        "success": False,
                        "error": result.error,
                    })

            success_count = sum(1 for r in results if r["success"])
            return jsonify({
                "success": True,
                "total": len(texts),
                "success_count": success_count,
                "results": results,
            })

        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500

    @app.route("/api/preview", methods=["POST"])
    def api_preview():
        """Quick preview synthesis (shorter text, lower quality)."""
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "error": "No data provided"}), 400

        text = data.get("text", "").strip()[:500]  # Limit preview to 500 chars
        if not text:
            return jsonify({"success": False, "error": "Empty text"}), 400

        engine_name = data.get("engine", "edge")
        voice = data.get("voice", "")

        try:
            engine = TTSEngineFactory.create(engine_name)
            result = asyncio.run(engine.synthesize(
                text=text,
                voice=voice,
                output_format="mp3",
            ))

            if result.success:
                return send_file(
                    io.BytesIO(result.audio_data),
                    mimetype="audio/mpeg",
                    as_attachment=False,
                )
            else:
                return jsonify({"success": False, "error": result.error}), 500

        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500

    return app
