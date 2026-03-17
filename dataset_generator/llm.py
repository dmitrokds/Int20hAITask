from langchain_google_genai import ChatGoogleGenerativeAI
import config

import re, json

from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate

import prompts

import logging, traceback



GEMINI = ChatGoogleGenerativeAI(
    api_key=config.GEMINI_API_KEY,
    model=config.GEMINI_MODEL
)




def clean_json(text: str):
    text = re.sub(r"^```json\s*|\s*```$", "", text.strip(), flags=re.DOTALL)
    return json.loads(text)


async def generate_root(intent: str, customer_satisfaction: int, quality_score: int) -> str:
    GEMINI.temperature = 0.8
    prompt = ChatPromptTemplate.from_messages([
        SystemMessagePromptTemplate.from_template(prompts.seed)
    ])

    MAX_TRIES = 3
    for tries in range(MAX_TRIES):
        response= None
        try:
            response = await GEMINI.ainvoke(
                prompt.format(
                    INTENT=intent,
                    CASE_TYPE=customer_satisfaction
                )
            )
            
            return response.content.strip()
        except Exception as e:
            if tries==MAX_TRIES-1:
                logging.warning("PROBLEM during generate_root")
                logging.warning(traceback.print_exc())
                if response:
                    logging.warning(repr(response.content))
                return ""

    

async def expand_node(chat: dict) -> dict:
    GEMINI.temperature = 0.1
    prompt = ChatPromptTemplate.from_messages([
        SystemMessagePromptTemplate.from_template(prompts.expander)
    ])
    
    MAX_TRIES = 3
    for tries in range(MAX_TRIES):
        response = None
        try:
            response = await GEMINI.ainvoke(
                prompt.format(
                    INTENT=chat.get("intent", ""),
                    CASE_TYPE=chat.get("customer_satisfaction", ""),
                    QUALITY_SCORE=chat.get("quality_score", ""),
                    
                    HISTORY="- "+"\n- ".join([f"{turn['speaker'].upper()}| {turn['message']}" for turn in chat.get("contents", [])]),
                    TURNS_NOW=len(chat.get("contents", [])),
                    
                    NEXT_SPEAKER = "customer" if chat.get("contents", [{}])[-1]["speaker"] == "agent" else "agent",
                    
                    BRENCH_NUMBER = config.BRENCH_NUMBER,
                    MIN_TURNS = config.MIN_REPLICS, 
                    MAX_TURNS = config.MAX_REPLICS-1
                )
            )
            
            branches = clean_json(response.content)

            return branches
        except Exception as e:
            if tries==MAX_TRIES-1:
                logging.warning("PROBLEM during node expanding")
                logging.warning(traceback.format_exc())
                if response:
                    logging.warning(repr(response.content))
                return {}

