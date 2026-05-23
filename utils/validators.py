"""Validation helpers for URLs and content."""

class Validators:
    @staticmethod
    def is_valid_url(url):
        raise NotImplementedError("Validators.is_valid_url must be implemented")

    @staticmethod
    def is_valid_content(text):
        raise NotImplementedError("Validators.is_valid_content must be implemented")
