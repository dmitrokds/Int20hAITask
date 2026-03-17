from pathlib import Path
import json
import logging
import dataset

import argparse


async def main():
    parser = argparse.ArgumentParser(description="Analyze all chats from a JSONL dataset")
    parser.add_argument("--dataset", "-d", required=True)
    args = parser.parse_args()
        
    dataset_path = args.dataset
    dataset_path = Path(dataset_path)
            
    try:
        with open(dataset_path, 'r', encoding='utf-8') as f:
            dataset_file = json.load(f)
    except:
        logging.error(f"parsing - {dataset_path} wasnt successfull")
        return
        
    results, spent_time = await dataset.analyze(dataset_file)

    with open("responses/response.json", 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
        
    logging.info(f"Saved {len(results)} conversation anlyses: Time_spent={spent_time}s - data saved into response.json")



if __name__ == "__main__":
    import asyncio
    
    import logging
    from pathlib import Path
    
    Path("logs").mkdir(parents=True, exist_ok=True)
    Path("responses").mkdir(parents=True, exist_ok=True)
    

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.StreamHandler(),    
            logging.FileHandler("logs/app.log", encoding="utf-8"),
        ],
    )
    
    
    asyncio.run(main())