# core/learning.py
import json
import os
import random
from core.llm import get_llm
from core.retriever import get_retriever
from core.utils import clean_answer

STATS_FILE = "outputs/stats.json"

def _load_stats():
    if os.path.exists(STATS_FILE):
        with open(STATS_FILE, "r") as f:
            return json.load(f)
    return {"quizzes": [], "flashcards": [], "weak_spots": []}

def _save_stats(stats):
    os.makedirs(os.path.dirname(STATS_FILE), exist_ok=True)
    with open(STATS_FILE, "w") as f:
        json.dump(stats, f, indent=2)

def generate_quiz(topic, level="intermediate", num_questions=5):
    """
    Generate a quiz on a given topic.
    Levels: beginner, intermediate, expert
    """
    llm = get_llm()
    retriever = get_retriever()
    docs = retriever.invoke(topic)

    prompt = f"""
    Create {num_questions} interview-style questions and answers on the topic "{topic}".
    Difficulty level: {level}.
    Format:
    Q1: <question>
    A1: <answer>
    ...
    """

    answer = llm.invoke(prompt)
    cleaned = clean_answer(answer)

    # Save stats
    stats = _load_stats()
    stats["quizzes"].append({"topic": topic, "level": level, "questions": cleaned})
    _save_stats(stats)

    return cleaned

def generate_flashcards(topic, num_cards=5):
    """
    Generate flashcards (Q/A pairs) for revision.
    """
    llm = get_llm()
    retriever = get_retriever()
    docs = retriever.invoke(topic)

    prompt = f"""
    Create {num_cards} flashcards for revision on "{topic}".
    Format:
    Q: <short question>
    A: <short answer>
    """

    answer = llm.invoke(prompt)
    cleaned = clean_answer(answer)

    # Save stats
    stats = _load_stats()
    stats["flashcards"].append({"topic": topic, "cards": cleaned})
    _save_stats(stats)

    return cleaned

def analyze_weak_spots():
    """
    Analyze stored quizzes/flashcards and highlight weak areas.
    Currently simulates by random pick until we integrate scoring.
    """
    stats = _load_stats()
    weak_spots = []

    if stats["quizzes"]:
        topics = [q["topic"] for q in stats["quizzes"]]
        weak_spots = random.sample(topics, min(2, len(topics)))

    summary = f"⚠️ You may need to review these topics more: {', '.join(weak_spots)}" if weak_spots else "✅ No weak spots detected yet."
    stats["weak_spots"].append({"analysis": summary})
    _save_stats(stats)

    return summary
