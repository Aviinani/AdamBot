"""
chatbot.py - Core Chatbot Logic for AdamBot
Navodita Infotech AI Internship Project
Author: [Your Name]

This module handles NLP processing, intent prediction,
confidence scoring, and conversation management.
"""

import json
import nltk
import numpy as np
import pickle
import random
from datetime import datetime

nltk.download('punkt', quiet=True)
nltk.download('punkt_tab', quiet=True)
nltk.download('wordnet', quiet=True)

from nltk.stem import WordNetLemmatizer
lemmatizer = WordNetLemmatizer()

# ─── Load saved training data ───────────────────────────────────────────────
words         = pickle.load(open('words.pkl', 'rb'))
tags          = pickle.load(open('tags.pkl', 'rb'))
training_data = pickle.load(open('training_data.pkl', 'rb'))

with open('intents.json') as f:
    intents = json.load(f)

# ─── Conversation history ────────────────────────────────────────────────────
conversation_history = []
CONFIDENCE_THRESHOLD = 0.2   # minimum score to accept a match


def bag_of_words(sentence):
    """Convert a sentence into a bag-of-words numeric array."""
    tokens = nltk.word_tokenize(sentence)
    tokens = [lemmatizer.lemmatize(w.lower()) for w in tokens]
    bag = [1 if w in tokens else 0 for w in words]
    return np.array(bag)


def predict_intent(sentence):
    """
    Find the best matching intent using dot-product similarity.
    Returns (tag, confidence_score).
    """
    bow = bag_of_words(sentence)
    best_tag   = "fallback"
    best_score = 0

    for item in training_data:
        bag, output = item[0], item[1]
        score = np.dot(bow, bag)
        if score > best_score:
            best_score = score
            best_tag   = tags[output.index(1)]

    # Normalize confidence to a 0-1 range
    max_possible = np.sum(bow)
    confidence   = (best_score / max_possible) if max_possible > 0 else 0

    if confidence < CONFIDENCE_THRESHOLD:
        best_tag = "fallback"

    return best_tag, round(confidence * 100, 1)


def get_response(tag):
    """Pick a random response for the matched intent."""
    for intent in intents['intents']:
        if intent['tag'] == tag:
            return random.choice(intent['responses'])
    return "I'm not sure about that. Try asking something else!"


def save_history(user_msg, bot_msg, tag, confidence):
    """Save each exchange to conversation history."""
    conversation_history.append({
        "time"      : datetime.now().strftime("%H:%M:%S"),
        "user"      : user_msg,
        "bot"       : bot_msg,
        "intent"    : tag,
        "confidence": confidence
    })


def export_history():
    """Export conversation history to a text file."""
    if not conversation_history:
        print("No conversation to export.")
        return
    filename = f"conversation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    with open(filename, 'w') as f:
        f.write("AdamBot - Conversation History\n")
        f.write("=" * 40 + "\n\n")
        for entry in conversation_history:
            f.write(f"[{entry['time']}]\n")
            f.write(f"You : {entry['user']}\n")
            f.write(f"Bot : {entry['bot']}\n")
            f.write(f"Intent: {entry['intent']} | Confidence: {entry['confidence']}%\n")
            f.write("-" * 40 + "\n")
    print(f"Conversation saved to {filename}")


def show_stats():
    """Show session statistics."""
    if not conversation_history:
        print("No conversation data yet.")
        return
    total = len(conversation_history)
    fallbacks = sum(1 for h in conversation_history if h['intent'] == 'fallback')
    avg_conf = sum(h['confidence'] for h in conversation_history) / total
    print(f"\n--- Session Stats ---")
    print(f"Total questions  : {total}")
    print(f"Answered          : {total - fallbacks}")
    print(f"Unanswered        : {fallbacks}")
    print(f"Avg confidence    : {avg_conf:.1f}%")
    print("---------------------\n")


def chat():
    """Main terminal chat loop."""
    print("\n" + "=" * 55)
    print("   AdamBot - General Knowledge Assistant")
    print("   Navodita Infotech AI Internship Project")
    print("=" * 55)
    print("\nCommands:")
    print("  'history' - show conversation history")
    print("  'stats'   - show session statistics")
    print("  'export'  - save conversation to file")
    print("  'quit'    - exit the chatbot")
    print("-" * 55 + "\n")

    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue

        # Special commands
        if user_input.lower() == 'quit':
            export_history()
            print("Bot: Goodbye! Hope you learned something today! ")
            break
        elif user_input.lower() == 'history':
            if not conversation_history:
                print("Bot: No conversation history yet.\n")
            else:
                print("\n--- Conversation History ---")
                for h in conversation_history:
                    print(f"[{h['time']}] You: {h['user']}")
                    print(f"         Bot: {h['bot']} ({h['confidence']}% confidence)")
                print()
            continue
        elif user_input.lower() == 'stats':
            show_stats()
            continue
        elif user_input.lower() == 'export':
            export_history()
            continue

        # Predict and respond
        tag, confidence = predict_intent(user_input)
        response        = get_response(tag)

        print(f"Bot: {response}")
        print(f"     [Intent: {tag} | Confidence: {confidence}%]\n")

        save_history(user_input, response, tag, confidence)


if __name__ == "__main__":
    chat()