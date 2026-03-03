"""Amazon Bedrock image generation using Titan Image Generator."""

from __future__ import annotations

import base64
import json
from io import BytesIO
from typing import Optional

import structlog
from PIL import Image
from tenacity import retry, stop_after_attempt, wait_exponential

from paperbanana.providers.base import ImageGenProvider

logger = structlog.get_logger()


class BedrockTitanImageGen(ImageGenProvider):
    """Amazon Bedrock image generation using Titan Image Generator.
    
    Uses Amazon Titan Image Generator G1 v2 for diagram generation.
    """

    def __init__(
        self,
        model: str = "amazon.titan-image-generator-v2:0",
        region: str = "us-west-2",
        profile_name: Optional[str] = None,
    ):
        self._model = model
        self._region = region
        self._profile_name = profile_name
        self._client = None

    @property
    def name(self) -> str:
        return "bedrock_titan"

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
            return True
        except Exception:
            return False

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
    async def generate(
        self,
        prompt: str,
        negative_prompt: Optional[str] = None,
        width: int = 1024,
        height: int = 1024,
        seed: Optional[int] = None,
    ) -> Image.Image:
        client = self._get_client()

        # Titan Image Generator v2 constraints
        MAX_PROMPT_LENGTH = 512
        MAX_DIMENSION = 1408
        
        # Truncate prompt if too long - keep the most important parts
        if len(prompt) > MAX_PROMPT_LENGTH:
            logger.warning(
                "Prompt too long for Titan, truncating intelligently",
                original_length=len(prompt),
                max_length=MAX_PROMPT_LENGTH
            )
            # Try to keep the beginning (instructions) and end (key details)
            # Split roughly: 200 chars from start, 300 chars from end
            if len(prompt) > 500:
                prompt = prompt[:200] + "..." + prompt[-(MAX_PROMPT_LENGTH-203):]
            else:
                prompt = prompt[:MAX_PROMPT_LENGTH]
        
        # Constrain dimensions to Titan's supported sizes
        # Titan supports: 320-1408 in multiples of 64, but only specific pairs
        TITAN_SUPPORTED = [512, 768, 1024]
        
        if width > 1024:
            width = 1024
        elif width not in TITAN_SUPPORTED:
            width = min(TITAN_SUPPORTED, key=lambda x: abs(x - width))
            
        if height > 1024:
            height = 1024
        elif height not in TITAN_SUPPORTED:
            height = min(TITAN_SUPPORTED, key=lambda x: abs(x - height))

        # Build request body for Titan Image Generator
        body = {
            "taskType": "TEXT_IMAGE",
            "textToImageParams": {
                "text": prompt,
            },
            "imageGenerationConfig": {
                "numberOfImages": 1,
                "quality": "premium",
                "height": height,
                "width": width,
            }
        }

        if negative_prompt:
            # Also truncate negative prompt
            if len(negative_prompt) > MAX_PROMPT_LENGTH:
                negative_prompt = negative_prompt[:MAX_PROMPT_LENGTH]
            body["textToImageParams"]["negativeText"] = negative_prompt

        if seed is not None:
            body["imageGenerationConfig"]["seed"] = seed

        # Invoke model
        response = client.invoke_model(
            modelId=self._model,
            body=json.dumps(body),
        )

        # Parse response
        response_body = json.loads(response["body"].read())
        
        logger.debug(
            "Bedrock Titan response",
            model=self._model,
        )

        # Extract image from response
        images = response_body.get("images", [])
        if not images:
            raise ValueError("No images returned from Titan Image Generator")

        # Decode base64 image
        image_data = base64.b64decode(images[0])
        return Image.open(BytesIO(image_data))
