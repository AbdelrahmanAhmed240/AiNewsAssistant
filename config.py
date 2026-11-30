import os
from dotenv import load_dotenv

load_dotenv()

# LLM configuration
GROQ_LLM_MODEL = "openai/gpt-oss-120b"

def get_llm(**kwargs):
    """Initialize and return Groq LLM."""
    from llama_index.llms.openai_like import OpenAILike
    groq_api_key = os.getenv("GROQ_API_KEY")
    if not groq_api_key:
        try:
            import streamlit as st
            groq_api_key = st.secrets.get("GROQ_API_KEY")
        except Exception:
            pass
    if not groq_api_key:
        raise ValueError("GROQ_API_KEY is missing from .env or Streamlit Secrets")
    kwargs.setdefault("context_window", 128000)
    kwargs.setdefault("max_tokens", 2048)
    return OpenAILike(
        model=GROQ_LLM_MODEL,
        api_base="https://api.groq.com/openai/v1",
        api_key=groq_api_key,
        is_chat_model=True,
        is_function_calling_model=True,
        **kwargs
    )