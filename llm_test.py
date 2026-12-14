import os
from dotenv import load_dotenv
from openai import OpenAI

# Загружаем переменные из файла .env
load_dotenv()

# Подключаемся к OpenRouter через стандартный клиент OpenAI
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

# Делаем первый запрос к бесплатной модели
response = client.chat.completions.create(
    model="openrouter/free",
    messages=[
        {"role": "user", "content": "Привет! Ответь одним предложением: ты готов помогать подбирать сантехнику Kerama Marazzi?"}
    ]
)

print(response.choices[0].message.content)