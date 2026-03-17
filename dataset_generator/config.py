GEMINI_API_KEY = "AIzaSyDKB0HKNxda49iwBRHqa0x6TEffLJClr8E"

GEMINI_MODEL = "gemini-flash-lite-latest"


# INTENTS = ["payment_issue","refund_request","billing_question","subscription_cancel","plan_change","pricing_question","trial_activation","account_access","account_security","profile_update","technical_error","feature_howto","feature_request","integration_setup","api_error","performance_issue","data_issue","notification_issue","order_status","return_exchange"]
INTENTS = ["payment_issue","refund_request","billing_question","subscription_cancel","plan_change"]
SATISFACTIONS_LEVEL = ["satisfied", "neutral", "unsatisfied"]
QUALITY_RANGE = range(1, 6)

MIN_REPLICS, MAX_REPLICS = 3, 5
BRENCH_NUMBER = 2

from pathlib import Path
DATASET_DIR = Path("dataset")