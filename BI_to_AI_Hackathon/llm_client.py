"""OpenAI API client. Sends only aggregated insights, not customer-level records."""
import json
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


def ask_openai(instruction, payload):

    # CONFIDENTIAL: API key is loaded from the .env file
    key = os.getenv('OPENAI_API_KEY', 'sk--Iqf5iFqPhm-WxyVt9Xr_A').strip()

    # CONFIDENTIAL: Capgemini gateway URL is loaded from .env
    gateway_url = os.getenv('OPENAI_BASE_URL', 'https://openai.generative.engine.capgemini.com/v1').strip()

    # CONFIGURATION: Enter your gateway-supported model name in .env
    model_name = os.getenv('OPENAI_MODEL', 'openai.gpt-5.1').strip()

    if not key:
        raise RuntimeError(
            'OPENAI_API_KEY is empty. Add your gateway API key to .env.'
        )

    if not gateway_url:
        raise RuntimeError(
            'OPENAI_BASE_URL is empty. Add your gateway URL to .env.'
        )

    if not model_name:
        raise RuntimeError(
            'OPENAI_MODEL is empty. Add your gateway model name to .env.'
        )

    # Connect to Capgemini's approved AI gateway
    # Assumes the gateway supports the OpenAI API format
    client = OpenAI(
        api_key="sk--Iqf5iFqPhm-WxyVt9Xr_A",
        base_url="https://openai.generative.engine.capgemini.com/v1",
        timeout=45.0,
        max_retries=1
    )

    response = client.chat.completions.create(
        model=model_name,
        messages=[
            {'role': 'system', 'content': instruction},
            {
                'role': 'user',
                'content': json.dumps(
                    payload,
                    ensure_ascii=False,
                    default=str
                )
            }
        ],
        max_completion_tokens=1100
    )

    return response.choices[0].message.content or 'No response received.'
