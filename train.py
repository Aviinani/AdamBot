"""
train.py - Training Module for AdamBot
Navodita Infotech AI Internship Project
Author: [Your Name]

This module processes intents.json and creates training data
using tokenization, lemmatization, and bag-of-words encoding.
"""

import json
import nltk
import numpy as np
import pickle

# Download required NLTK data
nltk.download('punkt', quiet=True)
nltk.download('punkt_tab', quiet=True)
nltk.download('wordnet', quiet=True)

from nltk.stem import WordNetLemmatizer

lemmatizer = WordNetLemmatizer()

print("=" * 50)
print("  AdamBot - Training Module")
print("=" * 50)

# Load intents
with open('intents.json') as f:
    data = json.load(f)

words = []
tags = []
docs = []

print("\n[1/4] Processing intents...")

# Process each intent
for intent in data['intents']:
    for pattern in intent['patterns']:
        word_list = nltk.word_tokenize(pattern)
        words.extend(word_list)
        docs.append((word_list, intent['tag']))
    if intent['tag'] not in tags:
        tags.append(intent['tag'])

print(f"      Found {len(tags)} intent tags")
print(f"      Found {len(docs)} training patterns")

# Clean up words
print("\n[2/4] Lemmatizing and cleaning vocabulary...")
words = [lemmatizer.lemmatize(w.lower()) for w in words if w.isalpha()]
words = sorted(set(words))
tags = sorted(set(tags))
print(f"      Vocabulary size: {len(words)} unique words")

# Save for later use
print("\n[3/4] Saving vocabulary and tags...")
pickle.dump(words, open('words.pkl', 'wb'))
pickle.dump(tags, open('tags.pkl', 'wb'))

# Create training data (bag of words)
print("\n[4/4] Building bag-of-words training data...")
training = []
for doc in docs:
    bag = []
    word_patterns = [lemmatizer.lemmatize(w.lower()) for w in doc[0]]
    for w in words:
        bag.append(1 if w in word_patterns else 0)
    output = [0] * len(tags)
    output[tags.index(doc[1])] = 1
    training.append([bag, output])

# Save training data
pickle.dump(training, open('training_data.pkl', 'wb'))

print("\n" + "=" * 50)
print("  Training Complete!")
print(f"  - {len(tags)} intents trained")
print(f"  - {len(words)} words in vocabulary")
print(f"  - {len(docs)} patterns processed")
print("=" * 50)
print("\nYou can now run: python chatbot.py")