import gemini

import logging, time

import json

import toon

async def analyze(dataset: list):
    results = []
    start_timer = time.perf_counter()
    start_timer_2 = time.perf_counter()
    
    for i, record in enumerate(dataset, start = 1):
        cid = record.get("conversation_id")
        chat = record.get("chat")
        
        try:
            analysis = await gemini.ai_analyze(toon.encode(chat))
        except Exception:
            logging.error(f"Analysis failed for {cid}")
            analysis = None
            
        if analysis:
            analysis["conversation_id"] = cid
            results.append(analysis)
            
        if i % 10 == 0:
            logging.info(f"Analysed {i} conversations: Time_spent={time.perf_counter()-start_timer_2}s - data saved into pre-response.json")
            start_timer_2 = time.perf_counter()

            with open("responses/pre-response.json", 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
                
    return results, time.perf_counter()-start_timer