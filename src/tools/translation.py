"""
Multi-Language Translation Support
Provides translation for citizen interactions using Cloud Translation API.
"""

import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

SUPPORTED_LANGUAGES = {
    "en": "English",
    "es": "Spanish",
    "zh": "Chinese (Simplified)",
    "vi": "Vietnamese",
    "ko": "Korean",
    "tl": "Tagalog",
    "ar": "Arabic",
    "fr": "French",
    "ht": "Haitian Creole",
    "ru": "Russian",
    "pt": "Portuguese",
    "ja": "Japanese",
}


def translate_response(
    text: str,
    target_language: str,
    source_language: str = "en",
) -> str:
    """
    Translate agent response to the citizen's preferred language.

    Args:
        text: Text to translate
        target_language: ISO 639-1 language code
        source_language: Source language (default: English)

    Returns:
        Translated text
    """
    if target_language == source_language:
        return text

    if target_language not in SUPPORTED_LANGUAGES:
        logger.warning("Unsupported language: %s", target_language)
        return text

    try:
        from google.cloud import translate_v2

        client = translate_v2.Client()
        result = client.translate(text, target_language=target_language, source_language=source_language)
        return result["translatedText"]
    except ImportError:
        logger.warning("google-cloud-translate not installed. Returning original text.")
        return text


def detect_language(text: str) -> str:
    """Detect the language of citizen input."""
    try:
        from google.cloud import translate_v2

        client = translate_v2.Client()
        result = client.detect_language(text)
        return result["language"]
    except ImportError:
        return "en"
