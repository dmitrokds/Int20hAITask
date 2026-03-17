import conversations

import config

import uuid, json, time


async def main():
    timer_start = time.perf_counter()
        
    chats = await conversations.batch()
    
    turns_total = len([
        turn
        for chat in chats
        for turn in chat["contents"]
    ])
    
    logging.info(f"Dataset created | chats={len(chats)}, turns_total={turns_total}, avg_turns={turns_total/len(chats)} | Time={time.perf_counter()-timer_start}s")
    
    with open(config.DATASET_DIR.joinpath(f"full.jsonl"), "w", encoding="utf-8") as f:
        json.dump([
            {
                "conversation_id": str(uuid.uuid4()),
                "chat": chat
            } for chat in chats
        ], f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    import asyncio
    
    import logging
    from pathlib import Path
    
    Path("logs").mkdir(parents=True, exist_ok=True)
    Path("dataset").mkdir(parents=True, exist_ok=True)
    

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.StreamHandler(),    
            logging.FileHandler("logs/app.log", encoding="utf-8"),
        ],
    )
        
    class ExcludeNoise(logging.Filter):
        def filter(self, record: logging.LogRecord) -> bool:
            return "google_genai.models" not in record.name
    for h in logging.getLogger().handlers:
        h.addFilter(ExcludeNoise())
    
    asyncio.run(main())
