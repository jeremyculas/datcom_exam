"""Configuration for chat module."""

import os
from dotenv import load_dotenv

load_dotenv()

# OpenAI Configuration
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://aiunifier.wonderfulrock-83cb33fd.australiaeast.azurecontainerapps.io")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "sk-zM2MxgXhXnusmExHx1sKyw")
MODEL_NAME = os.getenv("MODEL_NAME", "Gpt4o")

# Pricing (GPT-4o pricing - adjust if needed)
PROMPT_TOKEN_COST_PER_1K = 0.0025  # $0.0025 per 1K prompt tokens
COMPLETION_TOKEN_COST_PER_1K = 0.01  # $0.01 per 1K completion tokens

