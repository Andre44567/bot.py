import telebot
import os
import re
import urllib.request
import urllib.parse

TOKEN = os.environ.get("TOKEN")
bot = telebot.TeleBot(TOKEN)

playlists = {}

def search_song(query):
    query_encoded = urllib.parse.quote(query)
    url = f"https://www.youtube.com/results?search_query={query_encoded}"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        response = urllib.request.urlopen(req)
        html = response.read().decode('utf-8')
        video_ids = re.findall(r'watch\?v=([a-zA-Z0-9_-]{11})', html)
        if video_ids:
            return f"https://www.youtube.com/watch?v={video_ids[0]}"
        return None
    except:
        return None

@bot.message_handler(commands=['start'])
def start(message):
    text = (
        "🎵 *Բարի գալուստ Երգի Բոտ!*\n\n"
        "🔍 /search `<երգի անուն>` — որոնել\n"
        "➕ /add `<երգի անուն>` — պլեյլիստ ավելացնել\n"
        "📋 /playlist — իմ պլեյլիստը\n"
        "🗑 /remove `<համար>` — հեռացնել\n"
        "❓ /help — օգնություն"
    )
    bot.send_message(message.chat.id, text, parse_mode="Markdown")

@bot.message_handler(commands=['help'])
def help_cmd(message):
    text = (
        "❓ *Ինչպե՞ս օգտագործել*\n\n"
        "🔍 `/search Despacito`\n"
        "➕ `/add Despacito`\n"
        "📋 `/playlist`\n"
        "🗑 `/remove 2`"
    )
    bot.send_message(message.chat.id, text, parse_mode="Markdown")

@bot.message_handler(commands=['search'])
def search(message):
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        bot.send_message(message.chat.id, "⚠️ Գրիր՝ `/search <երգի անուն>`", parse_mode="Markdown")
        return
    query = parts[1]
    bot.send_message(message.chat.id, f"🔍 Որոնում եմ՝ *{query}*...", parse_mode="Markdown")
    link = search_song(query)
    if link:
        bot.send_message(message.chat.id, f"🎵 *{query}*\n\n🔗 {link}", parse_mode="Markdown")
    else:
        bot.send_message(message.chat.id, "😔 Չգտնվեց։ Փորձիր այլ անուն։")

@bot.message_handler(commands=['add'])
def add_to_playlist(message):
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        bot.send_message(message.chat.id, "⚠️ Գրիր՝ `/add <երգի անուն>`", parse_mode="Markdown")
        return
    song = parts[1]
    user_id = message.from_user.id
    if user_id not in playlists:
        playlists[user_id] = []
    if len(playlists[user_id]) >= 50:
        bot.send_message(message.chat.id, "⚠️ Պլեյլիստը լրիվ է (max 50)։")
        return
    playlists[user_id].append(song)
    bot.send_message(message.chat.id, f"✅ *{song}* ավելացվեց!\n📋 Ընդամենը՝ {len(playlists[user_id])} երգ", parse_mode="Markdown")

@bot.message_handler(commands=['playlist'])
def show_playlist(message):
    user_id = message.from_user.id
    if user_id not in playlists or not playlists[user_id]:
        bot.send_message(message.chat.id, "📋 Պլեյլիստը դատարկ է։\n➕ `/add <երգի անուն>`", parse_mode="Markdown")
        return
    text = "📋 *Իմ Պլեյլիստը՝*\n\n"
    for i, song in enumerate(playlists[user_id], 1):
        text += f"{i}. 🎵 {song}\n"
    text += "\n🗑 Հեռացնել՝ `/remove <համար>`"
    bot.send_message(message.chat.id, text, parse_mode="Markdown")

@bot.message_handler(commands=['remove'])
def remove_from_playlist(message):
    user_id = message.from_user.id
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2 or not parts[1].isdigit():
        bot.send_message(message.chat.id, "⚠️ Գրիր՝ `/remove <համար>`", parse_mode="Markdown")
        return
    index = int(parts[1]) - 1
    if user_id not in playlists or not playlists[user_id]:
        bot.send_message(message.chat.id, "📋 Պլեյլիստը դատարկ է։")
        return
    if index < 0 or index >= len(playlists[user_id]):
        bot.send_message(message.chat.id, "⚠️ Սխալ համար։")
        return
    removed = playlists[user_id].pop(index)
    bot.send_message(message.chat.id, f"🗑 *{removed}* հեռացվեց։", parse_mode="Markdown")

@bot.message_handler(func=lambda m: True)
def unknown(message):
    bot.send_message(message.chat.id, "❓ Գրիր /help կամ /search <երգի անուն>")

print("✅ Բոտը գործում է...")
bot.polling(none_stop=True)
