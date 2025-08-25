import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv('BOT_TOKEN')
USER_ID = os.getenv('USER_ID')
OPENROUTER_KEY = os.getenv('OPENROUTER_KEY')