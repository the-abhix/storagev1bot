import telebot
import random
import string
import os
import json
import logging

# ========== CONFIG ==========
BOT_TOKEN = os.getenv('BOT_TOKEN', '7657105201:AAFtEY3_HSWaWtWvllo0D1NerlHWaPJNmTk')
CHANNEL_ID = '@FileStorageV1'
Joinchannel = ['@DARKxCARDS','+wHssi1Z5Y6BiNTRl','@DARKxREDIRECT']

bot = telebot.TeleBot(BOT_TOKEN)

# ========== LOGGING SETUP ==========
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# ========== PERSISTENT STORAGE SETUP ==========
STORAGE_FILE = 'storage.json'

def load_storage():
    if os.path.exists(STORAGE_FILE):
        with open(STORAGE_FILE, 'r') as f:
            return json.load(f)
    else:
        return {}

def save_storage():
    with open(STORAGE_FILE, 'w') as f:
        json.dump(file_storage, f, indent=4)

file_storage = load_storage()
logging.info("File storage loaded successfully.")

# ========== UTILITY FUNCTIONS ==========
def generate_random_id():
    random_id = ''.join(random.choices(string.ascii_letters + string.digits, k=10))
    logging.debug(f"Generated random ID: {random_id}")
    return random_id

def is_user_in_channel(user_id):
    logging.debug(f"Checking if user {user_id} is in required channels.")
    if not Joinchannel:
        logging.info("Joinchannel list is empty; skipping join check.")
        return True
    for channel in Joinchannel:
        try:
            member_status = bot.get_chat_member(channel, user_id)
            logging.debug(f"User {user_id} status in {channel}: {member_status.status}")
            if member_status.status in ['member', 'administrator', 'creator']:
                return True
        except telebot.apihelper.ApiException as e:
            logging.error(f"Telegram API Exception checking user in channel {channel}: {e}")
        except Exception as e:
            logging.error(f"General Exception checking user in channel {channel}: {e}")
    return False

# ========== COMMAND HANDLERS ==========
@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.from_user.id

    if not is_user_in_channel(user_id):
        join_links = "\n".join([f"[{channel}](https://t.me/{channel.lstrip('@')})" for channel in Joinchannel])
        bot.send_message(
            message.chat.id,
            f"To use this bot, please join the following channel(s):\n{join_links}""\n after joining again type /start to get access ",
            parse_mode="Markdown"
        )
        return

    if " " in message.text:
        random_id = message.text.split(" ")[1]
        if random_id in file_storage:
            file_data = file_storage[random_id]
            bot.send_document(
                message.chat.id,
                file_data['file_id'],
                caption=file_data['caption']  # send original caption
            )
        else:
            bot.send_message(message.chat.id, "Invalid file link or the file does not exist.")
    else:
        bot.send_message(
            message.chat.id,
            "Welcome to the Secure File Storage Bot!\n\n" +
            "Instructions:\n" +
            "1. Send me any file, photo, video, or sticker.\n" +
            "2. I will securely store it and generate a unique link for access.\n" +
            "3. Use the link to retrieve the file anytime.\n" +
            "4. Your files are stored securely and privately.\n"
            "\n"
            "\n"
            "NOTE\n"
            "\n"
            "if anyone got caught using this bot in wrong way (p0xn or any thing) then the user will be permantly b4nnnned"
        )

# ========== FILE HANDLER ==========
@bot.message_handler(content_types=['document', 'photo', 'video', 'audio', 'sticker'])
def handle_file(message):
    try:
        forwarded_message = bot.forward_message(CHANNEL_ID, message.chat.id, message.message_id)
        random_id = generate_random_id()

        file_name = message.document.file_name if message.document else (
            "Sticker" if message.content_type == 'sticker' else "Unknown"
        )
        file_size = message.document.file_size if message.document else "Unknown"

        if isinstance(file_size, int):
            file_size = f"{file_size / 1024:.2f} KB"

        file_id = (
            forwarded_message.document.file_id if message.document else
            forwarded_message.sticker.file_id if message.sticker else
            forwarded_message.photo[-1].file_id if message.photo else
            forwarded_message.video.file_id if message.video else
            None
        )

        if not file_id:
            bot.send_message(message.chat.id, "Unsupported file type or failed to retrieve file ID.")
            return

        caption = message.caption if message.caption else "No caption provided."

        file_storage[random_id] = {
            'file_id': file_id,
            'file_name': file_name,
            'file_size': file_size,
            'caption': caption
        }

        save_storage()  # 🔴 Save after each new file

        bot.send_message(
            message.chat.id,
            f"✅ File saved successfully!\nHere is your file link:\n/start {random_id}"
        )
        logging.info(f"File stored with ID {random_id}")

    except Exception as e:
        logging.error(f"Error handling file: {e}")
        bot.send_message(message.chat.id, "❌ Failed to store file. Please try again.")

# ========== BOT POLLING ==========
if __name__ == '__main__':
    logging.info("Bot is running...")
    bot.infinity_polling()
