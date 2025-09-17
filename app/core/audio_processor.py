import os
import tempfile
import asyncio
from pathlib import Path
from typing import Optional
import yt_dlp
from pydub import AudioSegment
import ffmpeg
import aiofiles
from loguru import logger

class AudioProcessor:
    def __init__(self):
        self.temp_dir = tempfile.gettempdir()
    
    async def extract_audio_from_video(self, video_path: str) -> str:
        """Extrai áudio de arquivo de vídeo local"""
        try:
            output_path = os.path.join(self.temp_dir, f"audio_{os.path.basename(video_path)}.wav")
            
            # Usando ffmpeg para extrair áudio
            (
                ffmpeg
                .input(video_path)
                .output(output_path, acodec='pcm_s16le', ac=1, ar='16000')
                .overwrite_output()
                .run(quiet=True)
            )
            
            return output_path
        except Exception as e:
            logger.error(f"Erro ao extrair áudio: {e}")
            raise
    
    async def download_youtube_audio(self, youtube_url: str) -> str:
        """Baixa áudio de URL do YouTube"""
        try:
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': os.path.join(self.temp_dir, '%(id)s.%(ext)s'),
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'wav',
                    'preferredquality': '192',
                }],
                'quiet': True,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(youtube_url, download=True)
                audio_path = ydl.prepare_filename(info)
                # Corrigir extensão do arquivo
                audio_path = audio_path.rsplit('.', 1)[0] + '.wav'
                
            return audio_path
        except Exception as e:
            logger.error(f"Erro ao baixar áudio do YouTube: {e}")
            raise
    
    async def cleanup_temp_files(self, file_path: str):
        """Remove arquivos temporários"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
        except Exception as e:
            logger.warning(f"Erro ao limpar arquivo temporário: {e}")