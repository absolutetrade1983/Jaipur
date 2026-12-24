import os
from openai import OpenAI

NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1"

DEFAULT_MODELS = [
    "meta/llama-3.3-70b-instruct",
    "nvidia/llama-3.1-nemotron-70b-instruct",
    "deepseek-ai/deepseek-r1",
    "meta/llama-3.1-8b-instruct",
]


def get_nvidia_client(api_key: str) -> OpenAI:
    if not api_key:
        api_key = os.getenv("NVIDIA_API_KEY", "")
    if not api_key:
        raise ValueError("NVIDIA API Key is missing. Please enter it in the sidebar or set NVIDIA_API_KEY.")
    return OpenAI(base_url=NVIDIA_BASE_URL, api_key=api_key)


def run_analysis(api_key: str, model: str, system_prompt: str, user_prompt: str, temperature: float = 0.2) -> str:
    client = get_nvidia_client(api_key)
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=temperature,
        max_tokens=2048,
    )
    return response.choices[0].message.content
