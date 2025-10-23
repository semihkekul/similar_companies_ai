import re

class TextPreprocessor:
    def __init__(self):
        self._header_patterns = [r"^.*Header.*$"]
        self._footer_patterns =  [r"^.*Footer.*$"]
        self._special_chars = r"[^A-Za-z0-9\s\.,;:\'\"\?\!\-]"
        self._repeated_pattern = r"\.{2,}"

    def _remove_headers_footers(self, text):
        for pattern in self._header_patterns + self._footer_patterns:
            text = re.sub(pattern, "", text, flags=re.MULTILINE)
        return text.strip()

    def _remove_special_characters(self, text):
        text = re.sub(self._special_chars, "", text)
        return text.strip()

    def _remove_repeated_substrings(self, text):
        text = re.sub(self._repeated_pattern, ".", text)
        return text.strip()

    def _remove_extra_spaces(self, text):
        text = re.sub(r"\n\s*\n", "\n\n", text)
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    def preprocess_text(self, text):
        text = self._remove_headers_footers(text)
        text = self._remove_special_characters(text)
        text = self._remove_repeated_substrings(text)
        text = self._remove_extra_spaces(text)
        return text.strip()
