import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    gemini_api_key: str
    gemini_model: str
    max_output_tokens: int
    max_input_chars: int
    max_requests_per_minute: int
    max_chat_history: int
    ai_temperature: float

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            gemini_api_key=os.getenv("GEMINI_API_KEY", "").strip(),
            gemini_model=os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite").strip(),
            max_output_tokens=int(os.getenv("MAX_OUTPUT_TOKENS", "500")),
            max_input_chars=int(os.getenv("MAX_INPUT_CHARS", "6000")),
            max_requests_per_minute=int(os.getenv("MAX_REQUESTS_PER_MINUTE", "10")),
            max_chat_history=int(os.getenv("MAX_CHAT_HISTORY", "5")),
            ai_temperature=float(os.getenv("AI_TEMPERATURE", "0.2")),
        )

    def validate_startup(self) -> None:
        if not self.gemini_api_key or self.gemini_api_key == "your_api_key_here":
            raise RuntimeError("GEMINI_API_KEY must be set in the environment before startup.")
        if not self.gemini_model:
            raise RuntimeError("GEMINI_MODEL must not be empty.")
        if self.max_output_tokens < 1 or self.max_input_chars < 1:
            raise RuntimeError("AI token and input limits must be positive integers.")
        if self.max_requests_per_minute < 1 or self.max_chat_history < 0:
            raise RuntimeError("Rate and chat-history limits are invalid.")
        if not 0 <= self.ai_temperature <= 2:
            raise RuntimeError("AI_TEMPERATURE must be between 0 and 2.")


settings = Settings.from_env()
