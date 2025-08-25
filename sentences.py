import json
import random
import asyncio
from openai import AsyncOpenAI

from vocab import get_vocab_for_lesson
from config import OPENROUTER_KEY

sentences = []
client = AsyncOpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_KEY,
)

def get_prompt(webpage):
    prompt = """Your goal is to create translation exercises from English into Korean language.\n
    Each exercise is a json entry representing a sentence translation task that requires user to translate
    an english sentence into korean.

    Example of a task:
    {
        "kr": "나는 사과 한 개를 샀어",
        "en": "I bought one apple"
    }

    Generate a json array file with 10 tasks that would use the vocabulary listed below:
    """

    prompt += webpage

    prompt += '\n\REMEMBER: just output a json array with translation exercises based on the vocabulary.'
    return prompt

def get_prompt_conversation():
    prompt = """Your goal is to create translation exercises from English into Korean language.\n
    Each exercise is a json entry representing a sentence translation task that requires user to translate
    an english sentence into korean.

    Example of a task:
    {
        "kr": "나는 사과 한 개를 샀어",
        "en": "I bought one apple"
    }

    Make sure that tasks stay around A1-B1 level in Korean, use normal polite speech (요 ending)
    and focus on daily conversations and things you can ask people (hobbies, daily life, introductions etc)
    Reply with ONLY a json array file with 15 translation tasks on the suggested topics.
    """

    return prompt


def get_check_prompt(original, user_reply):
    prompt = """Your goal is to verify Korean translations of English sentences given by a language learning student.\n\n
    You are given a json object with the fields corresponsing to original korean sentence, expected translation and user translation.
    Reply ONLY with a single yes or no if you think the translation is correct or not. Any translation that makes sense should be enough, it doesn't have to match the original perfectly.

    Reply yes or no for the following translation:
    """

    prompt += "{\n"
    prompt += '"en": "' + original['en'] + '",'
    prompt += '"kr": "' + original['kr'] + '",'
    prompt += '"user_kr": "' + user_reply + '"\n}\n\n'

    prompt += '\n\REMEMBER: Just reply with yes or no'
    return prompt

def remove_last_first(s):
    return s.split('```json')[1].split('```')[0].strip('\n').strip()

async def fetch_new_sentences():
    global sentences
    prompt = get_prompt_conversation()
    completion = await client.chat.completions.create(
        model="google/gemma-3-4b-it:free",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    try:
        result_raw = completion.choices[0].message.content
        result_raw = remove_last_first(result_raw)
        result_json = json.loads(result_raw)
        print(f'Got {len(result_json)} new sentences.')
        return result_json
    except:
        return []

async def check_translation(original, user_reply):
    prompt = get_check_prompt(original, user_reply)
    completion = await client.chat.completions.create(
        model="google/gemma-3-4b-it:free",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    try:
        reply = completion.choices[0].message.content
        if reply.lower().strip() == 'yes':
            return True
    except:
        pass
    return False

async def get_random_sentence():
    global sentences
    if len(sentences) == 0:
        sentences = await fetch_new_sentences()
    if len(sentences) == 0:
        return None
    idx = random.randint(0, len(sentences) - 1)
    sentence = sentences.pop(idx)
    return sentence

if __name__ == "__main__":
    asyncio.run(check_translation({'en': 'I bought one apple', 'kr': '나는 사과 한 개를 샀어'}, 'I bought an apple'))
    