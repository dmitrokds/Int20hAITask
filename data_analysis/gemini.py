from google import genai
from google.genai import types

import config

import prompts

import asyncio, logging

logging.getLogger("google_genai").setLevel(logging.WARNING)
logging.getLogger("google_genai.models").setLevel(logging.WARNING)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)



CLIENT = genai.Client(
    api_key=config.GEMINI_API_KEY,
)

AGENT_CONFIG = types.GenerateContentConfig(
    response_mime_type="application/json",
    response_schema=genai.types.Schema(
        type = genai.types.Type.OBJECT,
        required = ["intent", "customer_satisfaction", "quality_score"],
        properties = {
            "intent": genai.types.Schema(
                type = genai.types.Type.STRING,
            ),
            "customer_satisfaction": genai.types.Schema(
                type = genai.types.Type.STRING,
            ),
            "quality_score": genai.types.Schema(
                type = genai.types.Type.NUMBER,
            ),
            "agent_mistakes": genai.types.Schema(
                type = genai.types.Type.ARRAY,
                items = genai.types.Schema(
                    type = genai.types.Type.OBJECT,
                    properties = {
                        "level": genai.types.Schema(
                            type = genai.types.Type.NUMBER,
                        ),
                        "description": genai.types.Schema(
                            type = genai.types.Type.STRING,
                        ),
                    },
                ),
            ),
        },
    ),
    system_instruction=[types.Part.from_text(text=prompts.analyzer)],
    temperature=0.5
)


semaphore = asyncio.Semaphore(10)


async def ai_analyze(
    input
):
    tries = 0
                
    while True:
        try:   
            async with semaphore:
                resp = CLIENT.models.generate_content(
                    model=config.GEMINI_MODEL,
                    contents=[types.Part.from_text(text=input)],
                    config=AGENT_CONFIG
                )
                
            logging.info(f"Response status 200, Usage: total - {resp.usage_metadata.total_token_count} prompt - {resp.usage_metadata.prompt_token_count} candidates - {resp.usage_metadata.candidates_token_count} thoughts - {resp.usage_metadata.thoughts_token_count}")
            if resp.parsed:
                return resp.parsed
            
            logging.info(f"Results wasnt parsed - {resp.text}")
            if tries==3:
                raise f"Results wasnt parsed - {resp.text}"
            
            tries += 1
            
        except Exception as e:
            if getattr(e, "code", None) == 429:
                logging.info(f"Response status 429, {e.args}")
            elif getattr(e, "code", None) == 503 and getattr(e, "message", None) == "The model is overloaded. Please try again later.":
                logging.info(f"Response status 503, {e.args}")
            else:
                logging.info(f"Response status eror, input:{input}")
                raise e