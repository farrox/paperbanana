"""Amazon Bedrock VLM provider using Claude."""

from __future__ import annotations

import base64
import json
from io import BytesIO
from typing import Optional

import structlog
from PIL import Image
from tenacity import retry, stop_after_attempt, wait_exponential

from paperbanana.providers.base import VLMProvider

logger = structlog.get_logger()


class BedrockVLM(VLMProvider):
    """Amazon Bedrock VLM using Claude models.
    
    Supports Claude 3 models (Opus, Sonnet, Haiku) via AWS Bedrock.
    Uses boto3 for AWS authentication and API calls.
    """

    def __init__(
        self,
        model: str = "anthropic.claude-3-5-sonnet-20241022-v2:0",
        region: str = "us-west-2",
        profile_name: Optional[str] = None,
    ):
        self._model = model
        self._region = region
        self._profile_name = profile_name
        self._client = None

    @property
    def name(self) -> str:
        return "bedrock"

    @property
    def model_name(self) -> str:
        return self._model

    def _get_client(self):
        if self._client is None:
            try:
                import boto3
                
                session_kwargs = {"region_name": self._region}
                if self._profile_name:
                    session_kwargs["profile_name"] = self._profile_name
                
                session = boto3.Session(**session_kwargs)
                self._client = session.client("bedrock-runtime")
            except ImportError:
                raise ImportError(
                    "boto3 is required for Bedrock provider. "
                    "Install with: pip install boto3"
                )
        return self._client

    def is_available(self) -> bool:
        try:
            client = self._get_client()
            # Test connection
            return True
        except Exception:
            return False

    def _image_to_base64(self, image: Image.Image) -> str:
        """Convert PIL Image to base64 string."""
        buffered = BytesIO()
        image.save(buffered, format="PNG")
        return base64.b64encode(buffered.getvalue()).decode("utf-8")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
    async def generate(
        self,
        prompt: str,
        images: Optional[list[Image.Image]] = None,
        system_prompt: Optional[str] = None,
        temperature: float = 1.0,
        max_tokens: int = 4096,
        response_format: Optional[str] = None,
    ) -> str:
        client = self._get_client()

        # Build messages in Claude format
        content = []
        
        if images:
            for img in images:
                b64_image = self._image_to_base64(img)
                content.append({
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": "image/png",
                        "data": b64_image,
                    }
                })
        
        content.append({
            "type": "text",
            "text": prompt
        })

        # Build request body
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": [
                {
                    "role": "user",
                    "content": content
                }
            ]
        }

        if system_prompt:
            body["system"] = system_prompt

        # Invoke model
        response = client.invoke_model(
            modelId=self._model,
            body=json.dumps(body),
        )

        # Parse response
        response_body = json.loads(response["body"].read())
        
        logger.debug(
            "Bedrock response",
            model=self._model,
            usage=response_body.get("usage"),
        )

        # Extract text from response
        text_content = []
        for content_block in response_body.get("content", []):
            if content_block.get("type") == "text":
                text_content.append(content_block.get("text", ""))
        
        return "".join(text_content)
