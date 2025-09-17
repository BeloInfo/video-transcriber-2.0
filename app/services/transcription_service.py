from abc import ABC, abstractmethod
from typing import List, Dict, Optional
import whisper
from openai import OpenAI
import asyncio
from loguru import logger
from app.core.config import ModelType, settings

class TranscriptionResult:
    def __init__(self, text: str, segments: List[Dict] = None, language: str = None):
        self.text = text
        self.segments = segments or []
        self.language = language

class TranscriptionService(ABC):
    @abstractmethod
    async def transcribe(self, audio_path: str, language: Optional[str] = None):
        pass

class WhisperLocalService(TranscriptionService):
    def __init__(self):
        self.model = whisper.load_model(settings.WHISPER_MODEL_SIZE)
    
    async def transcribe(self, audio_path: str, language: Optional[str] = None):
        try:
            # Executar em thread separada para não bloquear
            loop = asyncio.get_event_loop()
            
            # ✅ CORRIGIDO: Removido word_timestamps e usando parâmetros corretos
            result = await loop.run_in_executor(
                None, 
                lambda: self.model.transcribe(
                    audio_path, 
                    language=language,
                    verbose=False,
                    # word_timestamps foi removido, usamos task para forçar timestamps
                    task="transcribe"
                )
            )
            
            return TranscriptionResult(
                text=result["text"],
                segments=result.get("segments", []),
                language=result.get("language", "en")
            )
        except Exception as e:
            logger.error(f"Erro na transcrição Whisper: {e}")
            raise

class OpenAIService(TranscriptionService):
    def __init__(self):
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY não configurada")
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
    
    async def transcribe(self, audio_path: str, language: Optional[str] = None):
        try:
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                lambda: self._transcribe_sync(audio_path, language)
            )
            return result
        except Exception as e:
            logger.error(f"Erro na transcrição OpenAI: {e}")
            raise
    
    def _transcribe_sync(self, audio_path: str, language: Optional[str] = None):
        with open(audio_path, "rb") as audio_file:
            transcript = self.client.audio.transcriptions.create(
                file=audio_file,
                model="whisper-1",
                language=language,
                response_format="verbose_json"
            )
        
        # Converter para formato compatível
        segments = []
        if hasattr(transcript, 'words'):
            for word in transcript.words:
                segments.append({
                    'start': word.start,
                    'end': word.end,
                    'text': word.word
                })
        elif hasattr(transcript, 'segments'):
            for segment in transcript.segments:
                segments.append({
                    'start': segment.start,
                    'end': segment.end,
                    'text': segment.text
                })
        
        return TranscriptionResult(
            text=transcript.text,
            segments=segments,
            language=getattr(transcript, 'language', 'en')
        )

class TranscriptionFactory:
    @staticmethod
    def get_service(model_type: ModelType) -> TranscriptionService:
        if model_type == ModelType.WHISPER_LOCAL:
            return WhisperLocalService()
        elif model_type == ModelType.OPENAI:
            return OpenAIService()
        elif model_type == ModelType.GOOGLE:
            raise NotImplementedError("Google Cloud Speech ainda não implementado")
        else:
            raise ValueError(f"Modelo não suportado: {model_type}")