import json
from typing import Dict, Tuple
from litellm import completion
from tenacity import retry, stop_after_attempt, wait_exponential
from src.config import config

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
def call_llm(prompt: str) -> Tuple[Dict, int]:
    """Call LLM with retry logic."""
    response = completion(
        model=config.LLM_MODEL,
        messages=[{"role": "user", "content": prompt}],
        api_key=config.LLM_API_KEY,
        base_url=config.LLM_BASE_URL if config.LLM_BASE_URL else None,
        max_tokens=config.MAX_TOKENS,
        temperature=0.3
    )

    content = response.choices[0].message.content
    token_usage = response.usage.total_tokens

    # Extract JSON from response
    start = content.find('{')
    end = content.rfind('}') + 1
    if start != -1 and end > start:
        json_str = content[start:end]
        result = json.loads(json_str)
    else:
        raise ValueError("No valid JSON found in response")

    return result, token_usage
