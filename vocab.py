import json
import random

all_vocab = {}
vocab_list = []

with open('vocab.json', "r", encoding="utf-8") as f:
    all_vocab = json.load(f)
    vocab_list = list(all_vocab.items())
    print(f'Loaded {len(vocab_list)} words.')

def get_random_word():
    print(random.choice(vocab_list))
    return random.choice(vocab_list)

def get_vocab_for_lesson(lesson_idx):
    result = ''
    for item in vocab_list:
        kr = item[0]
        if item[1]['lesson'] == lesson_idx:
            en = item[1]['en']
            result += f'kr - en\n'
    return result