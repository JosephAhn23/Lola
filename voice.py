"""Voice I/O module for the Travel Agent.

Handles:
- Speech-to-text via OpenAI Whisper (local)
- Text-to-speech via pyttsx3 (offline, no API keys needed)
"""
import os
import tempfile
import warnings
from pathlib import Path
from typing import Optional

warnings.filterwarnings("ignore")

try:
    import whisper
    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False
    print("⚠️  Whisper not installed. Speech-to-text will be disabled.")

try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False
    print("⚠️  pyttsx3 not installed. Text-to-speech will be disabled.")


class VoiceTranscriber:
    """Handles speech-to-text using OpenAI Whisper (local)."""

    def __init__(self, model_size: str = "base"):
        """Initialize Whisper transcriber.

        Args:
            model_size: 'tiny', 'base', 'small', 'medium', 'large'
                       Smaller = faster, less accurate
                       Larger = slower, more accurate
        """
        self.model_size = model_size
        self.model = None
        self._load_model()

    def _load_model(self):
        """Load Whisper model on first use."""
        if not WHISPER_AVAILABLE:
            print("❌ Whisper not available. Install with: pip install openai-whisper")
            return

        print(f"🧠 Loading Whisper {self.model_size} model (may take 30s on first run)...")
        try:
            self.model = whisper.load_model(self.model_size)
            print(f"✅ Whisper {self.model_size} loaded")
        except Exception as e:
            print(f"❌ Failed to load Whisper: {e}")

    def transcribe(self, audio_path: str, language: Optional[str] = "en") -> str:
        """Transcribe audio file to text.

        Args:
            audio_path: Path to audio file (wav, mp3, m4a, etc.)
            language: Language code ('en', 'es', 'fr', etc.) or None for auto-detect

        Returns:
            Transcribed text
        """
        if not self.model:
            return "[Speech-to-text unavailable]"

        try:
            print(f"🎤 Transcribing audio: {audio_path}")
            result = self.model.transcribe(audio_path, language=language)
            text = result.get("text", "").strip()
            print(f"✅ Transcribed: {text[:100]}...")
            return text
        except Exception as e:
            print(f"❌ Transcription error: {e}")
            return "[Transcription failed]"


class VoiceSynthesizer:
    """Handles text-to-speech using pyttsx3 (offline)."""

    def __init__(self, rate: int = 150, volume: float = 0.9):
        """Initialize TTS engine.

        Args:
            rate: Speech rate (words per minute), default 150
            volume: Volume level (0.0 to 1.0), default 0.9
        """
        self.rate = rate
        self.volume = volume
        self.engine = None
        self._init_engine()

    def _init_engine(self):
        """Initialize pyttsx3 engine."""
        if not TTS_AVAILABLE:
            print("❌ pyttsx3 not available. Install with: pip install pyttsx3")
            return

        try:
            self.engine = pyttsx3.init()
            self.engine.setProperty("rate", self.rate)
            self.engine.setProperty("volume", self.volume)
            print("✅ TTS engine initialized")
        except Exception as e:
            print(f"❌ Failed to initialize TTS: {e}")

    def synthesize_to_file(self, text: str, output_path: str) -> bool:
        """Synthesize text to audio file.

        Args:
            text: Text to speak
            output_path: Path to save audio file (e.g., "response.wav")

        Returns:
            True if successful, False otherwise
        """
        if not self.engine:
            return False

        try:
            print(f"🔊 Synthesizing: {text[:50]}...")
            self.engine.save_to_file(text, output_path)
            self.engine.runAndWait()

            if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                print(f"✅ Audio saved: {output_path}")
                return True
            else:
                print(f"⚠️  Audio file not created or empty")
                return False
        except Exception as e:
            print(f"❌ TTS error: {e}")
            return False

    def synthesize_to_temp_file(self, text: str) -> Optional[str]:
        """Synthesize text to a temporary audio file.

        Args:
            text: Text to speak

        Returns:
            Path to temporary audio file, or None if failed
        """
        try:
            temp_file = tempfile.NamedTemporaryFile(
                suffix=".wav",
                delete=False,
                prefix="travel_agent_"
            )
            temp_path = temp_file.name
            temp_file.close()

            if self.synthesize_to_file(text, temp_path):
                return temp_path
            else:
                os.remove(temp_path)
                return None
        except Exception as e:
            print(f"❌ Failed to create temp audio file: {e}")
            return None


# Global instances (lazy-loaded on first use)
_transcriber: Optional[VoiceTranscriber] = None
_synthesizer: Optional[VoiceSynthesizer] = None


def get_transcriber(model_size: str = "base") -> VoiceTranscriber:
    """Get or create the global transcriber instance."""
    global _transcriber
    if _transcriber is None:
        _transcriber = VoiceTranscriber(model_size)
    return _transcriber


def get_synthesizer(rate: int = 150, volume: float = 0.9) -> VoiceSynthesizer:
    """Get or create the global synthesizer instance."""
    global _synthesizer
    if _synthesizer is None:
        _synthesizer = VoiceSynthesizer(rate, volume)
    return _synthesizer


# Convenience functions for Gradio integration

def transcribe_audio(audio_path: str) -> str:
    """Transcribe audio file to text.

    Args:
        audio_path: Path to audio file from Gradio Audio component

    Returns:
        Transcribed text
    """
    if not audio_path:
        return "[No audio provided]"

    transcriber = get_transcriber()
    return transcriber.transcribe(audio_path)


def speak_text(text: str, save_to_file: bool = True) -> Optional[str]:
    """Convert text to speech.

    Args:
        text: Text to speak
        save_to_file: If True, save to temp file and return path
                      If False, play directly via speaker

    Returns:
        Path to audio file (if save_to_file=True), or None
    """
    if not text:
        return None

    synthesizer = get_synthesizer()

    if save_to_file:
        return synthesizer.synthesize_to_temp_file(text)
    else:
        # Play directly to speaker (no file return)
        synthesizer.synthesize_to_file(text, "temp_play.wav")
        return None
