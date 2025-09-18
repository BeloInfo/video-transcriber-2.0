import os
import tempfile
import asyncio
from typing import Optional
from pathlib import Path
from loguru import logger

from app.core.audio_processor import AudioProcessor
from app.services.transcription_service import TranscriptionServiceFactory, ModelType
from app.core.output_formatters import OutputFormatter

class VideoTranscriber:
    def __init__(self, model_type: ModelType = ModelType.WHISPER_LOCAL):
        # Definir o tipo de modelo a ser utilizado
        self.model_type = model_type
        
        # Inicializar o processador de áudio
        self.audio_processor = AudioProcessor()
        
        # Obter o serviço de transcrição correspondente ao modelo
        self.transcription_service = TranscriptionServiceFactory.get_service(model_type)
    
    async def transcribe_file(self, file_path: str, language: Optional[str] = None):
        """Transcreve arquivo de vídeo local"""
        try:
            # Verificar se o arquivo existe
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"Arquivo não encontrado: {file_path}")
            
            # Extrair o áudio do vídeo
            audio_path = await self.audio_processor.extract_audio_from_video(file_path)
            
            # Realizar a transcrição
            result = await self.transcription_service.transcribe(audio_path, language)
            
            # Limpar arquivos temporários
            await self.audio_processor.cleanup_temp_files(audio_path)
            
            return result
        except Exception as e:
            logger.error(f"Erro na transcrição do arquivo: {e}")
            raise
    
    async def transcribe_youtube(self, youtube_url: str, language: Optional[str] = None):
        """Transcreve vídeo do YouTube"""
        try:
            # Baixar áudio do YouTube
            audio_path = await self.audio_processor.download_youtube_audio(youtube_url)
            
            # Realizar a transcrição
            result = await self.transcription_service.transcribe(audio_path, language)
            
            # Limpar arquivos temporários
            await self.audio_processor.cleanup_temp_files(audio_path)
            
            return result
        except Exception as e:
            logger.error(f"Erro na transcrição do YouTube: {e}")
            raise
    
    async def transcribe_upload(self, file, language: Optional[str] = None):
        """Transcreve arquivo enviado via upload"""
        try:
            # Salvar arquivo temporariamente
            temp_dir = tempfile.gettempdir()
            temp_path = os.path.join(temp_dir, file.filename)
            
            # Salvar o conteúdo do upload no arquivo temporário
            content = await file.read()
            with open(temp_path, 'wb') as f:
                f.write(content)
            
            # Realizar a transcrição
            result = await self.transcribe_file(temp_path, language)
            
            # Limpar arquivo temporário
            await self.audio_processor.cleanup_temp_files(temp_path)
            
            return result
        except Exception as e:
            logger.error(f"Erro na transcrição do upload: {e}")
            raise
