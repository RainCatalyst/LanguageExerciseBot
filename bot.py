from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import asyncio
import random


from config import BOT_TOKEN, USER_ID
from vocab import get_random_word
from sentences import get_random_sentence, check_translation
from korean import compare_words

class TelegramBot:
    def __init__(self, token: str, user_id: str):
        self.token = token
        self.user_id = int(user_id)
        self.application = Application.builder().token(self.token).build()
        self.current_item = None
        self.is_sentence = False
        self.delayed_task = None

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await self.send_next_item()

    async def send_next_item(self):
        if random.choice([True, True, True]):  # Randomly choose between word or sentence
            self.current_item = get_random_word()
            self.is_sentence = False
            message = f"Translate: {self.current_item[1]['en']}"
        else:
            self.current_item = await get_random_sentence()
            self.is_sentence = True
            message = f"Translate this sentence: {self.current_item['en']}"
        
        if self.current_item:
            await self.application.bot.send_message(self.user_id, text=message)
        else:
            self.current_item = get_random_word()
            self.is_sentence = False
            message = f"Translate: {self.current_item[1]['en']}"
            await self.application.bot.send_message(self.user_id, text=message)
    
    async def check_answer(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if self.current_item == None:
            return
        user_response = update.message.text.strip()
        correct = 0 # 0 - incorrect, 1 - almost correct, 2 - correct
        confidence = 0
        correct_answer = None
        question = None
        if self.is_sentence:
            correct_answer = self.current_item['kr']
            question = self.current_item['en']
            is_correct = await check_translation(self.current_item, user_response)
            correct = 2 if is_correct else 0
        else:
            correct_answer = self.current_item[0]
            question = self.current_item[1]['en']
            confidence = compare_words(user_response, correct_answer)
            if confidence == 100:
                correct = 2
            elif confidence > 80:
                correct = 1
            else:
                correct = 0
        
        if correct == 2:
            await update.message.reply_text(f"✅ Correct!\n{question} - {correct_answer}")
            self.cancel_delayed_task()
            self.delayed_task = asyncio.create_task(self.delayed_next_item())
        elif correct == 1:
            await update.message.reply_text(f"🟡 Almost correct... (confidence {confidence})")
        else:
            await update.message.reply_text(f"❌ Wrong (confidence {confidence})!\n{question} - {correct_answer}")
            self.cancel_delayed_task()
            self.delayed_task = asyncio.create_task(self.delayed_next_item())

    def cancel_delayed_task(self):
        if self.delayed_task and not self.delayed_task.done():
            self.delayed_task.cancel()

    async def delayed_next_item(self):
        try:
            await asyncio.sleep(1)
            await self.send_next_item()
        except asyncio.CancelledError:
            pass  # Task was cancelled, do nothing

    def run(self):
        self.application.add_handler(CommandHandler("next", self.start_command))
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.check_answer))
        self.application.run_polling()

if __name__ == "__main__":
    bot = TelegramBot(BOT_TOKEN, USER_ID)
    bot.run()