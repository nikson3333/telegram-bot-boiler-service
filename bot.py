import os
import telebot
from telebot import types
from google.colab import userdata

bot = telebot.TeleBot(userdata.get("BOT_TOKEN"))

OWNER_ID = 123456789   # впиши свой рабочий id
PRESENTATION = "/content/presentation.pdf"

ECONOM = (
    "Тариф «Эконом» — 500 000 тг в месяц.\n"
    "Включает:\n"
    "• обслуживание котельной"
)

STANDARD = (
    "Тариф «Стандарт» — 1 000 000 тг в месяц.\n"
    "Включает:\n"
    "• аварийную группу реагирования\n"
    "• обслуживание котельной\n"
    "• обслуживание теплопункта"
)

TARIFFS = (
    "У нас два тарифа обслуживания:\n\n"
    + ECONOM + "\n\n" + STANDARD +
    "\n\nЧтобы обсудить подробности, запишитесь на консультацию."
)

answers = {
    "эконом": ECONOM,
    "стандарт": STANDARD,
    "тариф": TARIFFS,
    "цен": TARIFFS,
    "стоимост": TARIFFS,
    "аварий": "Аварийная группа реагирования входит в тариф «Стандарт» (1 000 000 тг в месяц). В тарифе «Эконом» её нет."
}

def answer(text):
    text = text.lower()
    for key in answers:
        if key in text:
            return answers[key]
    return "Не понял вопрос. Нажмите одну из кнопок ниже."

def main_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("О компании")
    markup.add("Тарифы")
    markup.add("Эконом", "Стандарт")
    markup.add("Записаться на консультацию")
    return markup

@bot.message_handler(commands=["start"])
def start(message):
    bot.send_message(
        message.chat.id,
        "Здравствуйте! Мы обслуживаем котельные и теплопункты. Выберите, что вас интересует:",
        reply_markup=main_menu()
    )

@bot.message_handler(func=lambda m: m.text == "О компании")
def about(message):
    if os.path.exists(PRESENTATION):
        bot.send_message(message.chat.id, "Отправляю презентацию компании...")
        with open(PRESENTATION, "rb") as f:
            bot.send_document(message.chat.id, f, caption="Презентация компании")
    else:
        bot.send_message(message.chat.id, "Презентация скоро появится. Пока вы можете посмотреть тарифы или записаться на консультацию.", reply_markup=main_menu())

def get_booking(message):
    name = message.from_user.first_name
    if message.from_user.username:
        contact = "@" + message.from_user.username
    else:
        contact = "username нет"
    if message.text:
        text = message.text
    else:
        text = "(клиент отправил не текст)"
    bot.send_message(
        OWNER_ID,
        "Новая заявка на консультацию!\nИмя в Telegram: " + name + "\nКонтакт: " + contact + "\nСообщение: " + text
    )
    bot.send_message(
        message.chat.id,
        "Спасибо! Мы свяжемся с вами для подтверждения встречи.",
        reply_markup=main_menu()
    )

@bot.message_handler(func=lambda m: True)
def reply(message):
    if message.text and "запис" in message.text.lower():
        msg = bot.send_message(
            message.chat.id,
            "Напишите одним сообщением: ваше имя, номер телефона, удобные день и время, и что нужно обслуживать (котельная, теплопункт)."
        )
        bot.register_next_step_handler(msg, get_booking)
    elif message.text:
        bot.send_message(message.chat.id, answer(message.text), reply_markup=main_menu())

print("Бот запущен")
bot.infinity_polling()
