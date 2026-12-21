"""OpenAI API client. Sends only aggregated insights, not customer-level records."""
import json
import os
from dotenv import load_dotenv
from openai import OpenAI
import streamlit as st

load_dotenv()


def get_config(name, default=''):
    env_value = os.getenv(name)
    if env_value:
        return env_value.strip()

    try:
        secret_value = st.secrets.get(name)
        if secret_value:
            return str(secret_value).strip()
    except Exception:
        pass

    return default


def ask_openai(instruction, payload):

    key = get_config('OPENAI_API_KEY')
    gateway_url = get_config(
        'OPENAI_BASE_URL',
        'https://openai.generative.engine.capgemini.com/v1',
    )
    model_name = get_config('OPENAI_MODEL', 'openai.gpt-5.1')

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

    client = OpenAI(
        api_key=key,
        base_url=gateway_url,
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
