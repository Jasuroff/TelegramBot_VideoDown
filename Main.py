import os
import logging
from telethon import TelegramClient, events
import yt_dlp
import instaloader
import asyncio
from typing import Optional
import tempfile
import shutil
from dotenv import load_dotenv

# .env faylidan ma'lumotlarni o'qish
load_dotenv()

# Logging sozlamalari
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# MA'LUMOTLAR (o'zingizni ma'lumotlaringizni yozing!)
API_ID = os.getenv('API_ID', 27242530)  # O'z API_ID ingizni yozing
API_HASH = os.getenv('API_HASH', '5e55e27ecafc045e82951f99b98f3798')  # O'z API_HASH ingizni yozing
SESSION_NAME = 'video_downloader_bot'

# Yuklab olish papkasi (vaqtinchalik)
DOWNLOAD_PATH = os.path.join(tempfile.gettempdir(), "telegram_video_downloader")
os.makedirs(DOWNLOAD_PATH, exist_ok=True)


class VideoDownloader:
    def __init__(self):
        self.yt_dlp_opts = {
            'format': 'best[height<=1080]',
            'outtmpl': os.path.join(DOWNLOAD_PATH, '%(title)s.%(ext)s'),
            'quiet': True,
            'no_warnings': True,
            'max_filesize': 2000000000,  # 2GB limit
        }

        self.instaloader = instaloader.Instaloader(
            download_videos=True,
            download_video_thumbnails=False,
            download_geotags=False,
            download_comments=False,
            save_metadata=False
        )

    def cleanup_temp_files(self, file_paths: list):
        for file_path in file_paths:
            try:
                if os.path.isfile(file_path):
                    os.remove(file_path)
                elif os.path.isdir(file_path):
                    shutil.rmtree(file_path)
            except Exception as e:
                logger.error(f"Faylni o'chirishda xatolik: {e}")

    async def download_youtube(self, url: str) -> tuple[Optional[str], list]:
        temp_files = []
        try:
            with yt_dlp.YoutubeDL(self.yt_dlp_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)

                if os.path.exists(filename):
                    temp_files.append(filename)
                    return filename, temp_files
                else:
                    for ext in ['.mp4', '.webm', '.mkv']:
                        potential_file = filename.replace('.webm', ext)
                        if os.path.exists(potential_file):
                            temp_files.append(potential_file)
                            return potential_file, temp_files
            return None, temp_files
        except Exception as e:
            logger.error(f"YouTube yuklab olishda xatolik: {e}")
            self.cleanup_temp_files(temp_files)
            return None, []

    async def download_tiktok(self, url: str) -> tuple[Optional[str], list]:
        temp_files = []
        try:
            opts = self.yt_dlp_opts.copy()
            opts['format'] = 'best'

            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)

                if os.path.exists(filename):
                    temp_files.append(filename)
                    return filename, temp_files

                for ext in ['.mp4', '.webm', '.mkv']:
                    potential_file = filename.replace('.webm', ext)
                    if os.path.exists(potential_file):
                        temp_files.append(potential_file)
                        return potential_file, temp_files

            return None, temp_files
        except Exception as e:
            logger.error(f"TikTok yuklab olishda xatolik: {e}")
            self.cleanup_temp_files(temp_files)
            return None, []

    async def download_instagram(self, url: str) -> tuple[Optional[str], list]:
        temp_files = []
        try:
            if '/reel/' in url or '/p/' in url:
                shortcode = url.split('/')[-2]

                temp_dir = tempfile.mkdtemp()
                temp_files.append(temp_dir)

                post = instaloader.Post.from_shortcode(self.instaloader.context, shortcode)

                if post.is_video:
                    self.instaloader.download_post(post, target=temp_dir)

                    for file in os.listdir(temp_dir):
                        if file.endswith('.mp4'):
                            video_path = os.path.join(temp_dir, file)
                            return video_path, temp_files
            return None, temp_files
        except Exception as e:
            logger.error(f"Instagram yuklab olishda xatolik: {e}")
            self.cleanup_temp_files(temp_files)
            return None, []


async def main():
    client = TelegramClient(SESSION_NAME, API_ID, API_HASH)

    @client.on(events.NewMessage(pattern='/start'))
    async def start_handler(event):
        welcome_text = """
👋 Salom! Men video yuklab beruvchi botman.

Menga quyidagi platformalardan video linklarini yuboring:
• YouTube
• TikTok
• Instagram (Reels)

Video linkini yuboring, men uni yuklab beraman!
        """
        await event.reply(welcome_text)

    @client.on(events.NewMessage(pattern='/help'))
    async def help_handler(event):
        help_text = """
🔍 Qanday ishlatish:

1. Menga video linkini yuboring
2. Men videoni yuklab olaman
3. Sizga eng yaxshi sifatda yuboraman

⚠️ Eslatma: Katta videolar biroz vaqt olishi mumkin.
        """
        await event.reply(help_text)

    @client.on(events.NewMessage)
    async def message_handler(event):
        if event.message.text and event.message.text.startswith('/'):
            return

        url = event.message.text.strip()
        progress_msg = await event.reply("⏳ Video yuklanmoqda, biroz kuting...")

        downloader = VideoDownloader()
        video_path = None
        temp_files = []

        try:
            if 'youtube.com' in url or 'youtu.be' in url:
                video_path, temp_files = await downloader.download_youtube(url)
            elif 'tiktok.com' in url:
                video_path, temp_files = await downloader.download_tiktok(url)
            elif 'instagram.com' in url:
                video_path, temp_files = await downloader.download_instagram(url)
            else:
                await progress_msg.edit(
                    "❌ Noto'g'ri link formati. Faqat YouTube, TikTok va Instagram linklarini qabul qilaman.")
                return

            if video_path and os.path.exists(video_path):
                await client.send_file(
                    event.chat_id,
                    video_path,
                    caption="✅ Video tayyor!",
                    supports_streaming=True
                )
                await progress_msg.delete()
            else:
                await progress_msg.edit("❌ Videoni yuklab bo'lmadi. Iltimos, linkni tekshirib qayta yuboring.")

        except Exception as e:
            logger.error(f"Xatolik yuz berdi: {e}")
            await progress_msg.edit("❌ Xatolik yuz berdi. Iltimos, qaytadan urinib ko'ring.")

        finally:
            if temp_files:
                downloader.cleanup_temp_files(temp_files)

    await client.start()
    print("UserBot ishga tushdi...")

    me = await client.get_me()
    print(f"Bot nomi: {me.first_name}")
    print(f"Username: @{me.username}")
    print(f"Vaqtinchalik papka: {DOWNLOAD_PATH}")

    await client.run_until_disconnected()


if __name__ == '__main__':
    asyncio.run(main())