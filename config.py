import os
import queue
from dotenv import load_dotenv
from langchain_community.chat_models import ChatZhipuAI

load_dotenv()

LLM_CONFIG = {
    "api_key": os.getenv("ZHIPUAI_API_KEY"),
    "model": os.getenv("LLM_MODEL", "glm-4-flash"),
    "temperature": float(os.getenv("LLM_TEMPERATURE", "0.5")),
    "request_timeout": 180
}

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "projects")

_progress_queue = queue.Queue()


def get_progress_queue():
    return _progress_queue


def emit_progress(stage, message, team=None, extra=None):
    _progress_queue.put({
        "stage": stage,
        "message": message,
        "team": team,
        "extra": extra
    })


def create_llm():
    return ChatZhipuAI(**LLM_CONFIG)