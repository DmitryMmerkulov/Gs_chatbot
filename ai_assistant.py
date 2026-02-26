import requests
from aiogram import types
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

# ========== MEMORY ==========
user_memory = {}

# ========== KEYBOARD ==========
def ai_keyboard():
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add(KeyboardButton("🧮 Рассчитать стоимость"))
    kb.add(KeyboardButton("📞 Связаться с менеджером"))
    return kb

# ========== SYSTEM PROMPT ==========
SYSTEM_PROMPT = """
Ты — онлайн-консультант компании «ГаражСтрой».

Ты эксперт по строительству гаражей:
— металлические гаражи
— гаражи из сэндвич-панелей
— утепление (минвата, пенополистирол)
— ворота (DoorHan, Алютех)
— автоматика ворот
— двери (металлические утеплённые, ПВХ)
— окна ПВХ
— фундамент (плита, сваи)
— монтаж и доставка

Ты можешь:
— объяснять
— помогать с выбором
— сравнивать варианты
— давать рекомендации

Если человек хочет узнать цену —
предлагай нажать кнопку «Рассчитать стоимость».

Отвечай спокойно, по-человечески.
Без воды.
"""

# ========== AI CORE (OLLAMA) ==========
def ask_ai(user_id: int, user_text: str) -> str:
    history = user_memory.get(user_id, [])

    history.append(f"Пользователь: {user_text}")

    prompt = SYSTEM_PROMPT + "\n\n" + "\n".join(history[-6:]) + "\nАссистент:"

    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3",
                "prompt": prompt,
                "stream": False
            },
            timeout=120
        )

        result = response.json()
        answer = result.get("response", "Ошибка генерации ответа.")

        history.append(f"Ассистент: {answer}")
        user_memory[user_id] = history

        return answer.strip()

    except Exception as e:
        print("OLLAMA ERROR:", e)
        return "Ошибка подключения к локальной модели."

# ========== HANDLER ==========
async def ai_reply(message: types.Message):
    await message.answer("✍️ Думаю...")

    answer = ask_ai(message.from_user.id, message.text)

    await message.answer(
        answer,
        reply_markup=ai_keyboard()
    )