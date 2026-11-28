import os
from pathlib import Path
from pydantic import BaseModel, Field

try:
    from dotenv import load_dotenv
    # Load .env from project root
    env_file = Path(__file__).resolve().parent.parent / ".env"
    if env_file.exists():
        load_dotenv(env_file)
    load_dotenv()
except ImportError:
    pass

# Seamless Streamlit Cloud Secrets integration
try:
    import streamlit as st
    if hasattr(st, "secrets"):
        for k, v in st.secrets.items():
            if k not in os.environ and isinstance(v, str):
                os.environ[k] = v
except Exception:
    pass

class ForgeConfig(BaseModel):
    # LLM Settings
    provider: str = Field(default="auto", description="auto, openai, groq, ollama, or mock")
    model_name: str = Field(default="gpt-4o-mini", description="Model name for generation & judging")
    temperature: float = Field(default=0.2, description="Sampling temperature")
    api_key: str = Field(default="", description="API key override if not in env")
    base_url: str = Field(default="", description="Custom base URL for OpenAI-compatible/Ollama endpoints")
    
    # Factory Limits
    max_clarifying_questions: int = Field(default=5, description="Max questions intake interviewer can ask (mandated <= 5)")
    min_eval_cases: int = Field(default=20, description="Minimum eval test cases (mandated >= 20)")
    max_optimizer_iterations: int = Field(default=3, description="Max critic-optimizer loops (mandated <= 3)")
    target_pass_rate: float = Field(default=0.92, description="Target score threshold for stopping early")
    
    # Retrieval Defaults
    default_chunk_size: int = Field(default=500, description="Initial chunk character length")
    default_chunk_overlap: int = Field(default=100, description="Initial chunk overlap")
    default_top_k: int = Field(default=3, description="Initial top-k retrieved chunks")

    @classmethod
    def load_from_env(cls) -> "ForgeConfig":
        provider = os.getenv("FORGEAI_PROVIDER", "auto")
        model = os.getenv("FORGEAI_MODEL", "")
        api_key = os.getenv("OPENAI_API_KEY") or os.getenv("GROQ_API_KEY") or os.getenv("GEMINI_API_KEY") or ""
        base_url = os.getenv("OPENAI_BASE_URL", "")

        if not model:
            if os.getenv("GROQ_API_KEY"):
                model = os.getenv("FORGEAI_MODEL", "qwen/qwen3.8-27b")
                if provider == "auto":
                    provider = "groq"
            elif os.getenv("OPENAI_API_KEY"):
                model = "gpt-4o-mini"
                if provider == "auto":
                    provider = "openai"
            elif os.getenv("OLLAMA_BASE_URL"):
                model = "llama3"
                if provider == "auto":
                    provider = "ollama"
            else:
                model = "mock-open-model"
                if provider == "auto":
                    provider = "mock"

        return cls(
            provider=provider,
            model_name=model,
            api_key=api_key,
            base_url=base_url
        )

DEFAULT_CONFIG = ForgeConfig.load_from_env()
