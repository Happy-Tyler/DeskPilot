from deskpilot.settings import load_settings

import logging

from ollama import Client

logger = logging.getLogger(__name__)


class LLMService:

    def __init__(self, model="None"):

        self.model = model or load_settings().model_name

        self.client = Client(
            host="http://127.0.0.1:11434",
            timeout=120.0
        )

    def generate(self, prompt, system_prompt=None):

        messages = []

        if system_prompt:
            messages.append({
                "role": "system",
                "content": system_prompt
            })

        messages.append({
            "role": "user",
            "content": prompt
        })

        try:

            response = self.client.chat(
                model=self.model,
                messages=messages,
                think=False,
                options={
                    "temperature": 0.3,
                    "num_ctx": 2048,
                    "num_predict": 256
                }
            )

            content = response.message.content

            return content.strip() if content else None

        except Exception as error:

            logger.warning(
                "LLM generation failed: %s",
                error
            )

            return None
