from googletrans import Translator
import asyncio

async def tarjimon(user_text, user_lang):
    translator = Translator()
    # googletrans sync funksiyasini async qilib chaqiramiz
    result = await asyncio.to_thread(translator.translate, user_text, user_lang)
    return result.text
