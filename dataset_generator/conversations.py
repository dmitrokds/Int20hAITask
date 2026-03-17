import config

import json

import logging, time

import itertools, uuid, random

import llm

from copy import deepcopy



async def batch():
    conversations = []
    
    for intent, satisfaction, quality in itertools.product(
        config.INTENTS, config.SATISFACTIONS_LEVEL, config.QUALITY_RANGE
    ):
        timer_start = time.perf_counter()
        
        results = await specific(
            intent, satisfaction, quality
        )
        conversations.extend(results)
        
        logging.info(f"Conversaitons proccesssed | intent={intent}, satisfaction={satisfaction}, quality={quality} | Time={time.perf_counter()-timer_start}s\n\n\n")
        
        
        with open(config.DATASET_DIR.joinpath(f"{intent}_{satisfaction}_{quality}.jsonl"), "w", encoding="utf-8") as f:
            json.dump([
                {
                    "conversation_id": str(uuid.uuid4()),
                    "chat": chat
                } for chat in results
            ], f, ensure_ascii=False, indent=2)
    
    return conversations
            
            


async def specific(intent, customer_satisfaction, quality_score):
    root_turn = await llm.generate_root(intent, customer_satisfaction, quality_score)
    root_turn = {
        "speaker": "customer",
        "message": root_turn
    }

    root = {
        "intent": intent,
        "customer_satisfaction": customer_satisfaction,
        "quality_score": quality_score,
        "contents": [root_turn]
    }

    stack = [root]
    results = []
    
    round = 1
    max_turns = 1
    a_lot_of_turns = 0

    while stack:
        node = stack.pop(0)

        options = await llm.expand_node(node)

        for option in options.get("branches", []):
            # logging.info(option)
            
            new_node = deepcopy(node)
            new_node["contents"].append(deepcopy(option.get("turn")))

            if option.get("is_the_end", True):
                results.append(new_node)
            elif len(new_node["contents"]) >= config.MAX_REPLICS+1:
                a_lot_of_turns+=1
                results.append(new_node)
            else:
                if len(new_node["contents"])>max_turns: max_turns = len(new_node["contents"])
                stack.append(new_node)
                
        logging.info(f"ROUND {round}: stack={len(stack)}, results={len(results)}, max_turns={max_turns}, a_lot_of_turns={a_lot_of_turns}\n\n")
        round+=1
        
    random.shuffle(results)

    return results