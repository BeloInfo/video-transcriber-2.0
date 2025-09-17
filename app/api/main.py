from fastapi import FastAPI, File, UploadFile, HTTPException, Query, BackgroundTasks
from fastapi.responses import JSONResponse
from typing import Optional
import uuid
from pathlib import Path
from loguru import logger

# Importações relativas corrigidas
try:
    from ..core.config import ModelType, settings
    from ..core.transcriber import VideoTranscriber
    from ..core.output_formatters import OutputFormatter
except ImportError:
    # Fallback para importação absoluta
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent.parent))
    from app.core.config import ModelType, settings
    from app.core.transcriber import VideoTranscriber
    from app.core.output_formatters import OutputFormatter

# ✅ DEFINA A VARIÁVEL app EXPLICITAMENTE
app = FastAPI(
    title="Video Transcriber API",
    version="1.0.0",
    description="API para transcrição de vídeos de múltiplas fontes",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Dicionário para armazenar tarefas em processamento
processing_tasks = {}

@app.post("/transcribe/upload/sync")
async def transcribe_upload_sync(
    file: UploadFile = File(...),
    model_type: ModelType = Query(ModelType.WHISPER_LOCAL),
    language: Optional[str] = Query(None),
    output_format: str = Query("txt"),
    include_timestamps: bool = Query(False)
):
    """
    Transcreve um arquivo de vídeo de forma síncrona
    """
    try:
        logger.info(f"Iniciando transcrição para arquivo: {file.filename}")
        
        transcriber = VideoTranscriber(model_type)
        result = await transcriber.transcribe_upload(file, language)
        
        if output_format == "srt" and result.segments:
            content = OutputFormatter.format_srt(result.segments)
            filename = f"{Path(file.filename).stem}.srt"
            content_type = "application/x-subrip"
        elif output_format == "json":
            content = OutputFormatter.format_json(result)
            filename = f"{Path(file.filename).stem}.json"
            content_type = "application/json"
        else:
            content = OutputFormatter.format_txt(result, include_timestamps)
            filename = f"{Path(file.filename).stem}.txt"
            content_type = "text/plain"
        
        return JSONResponse({
            "filename": filename,
            "content": content,
            "language": result.language,
            "content_type": content_type
        })
        
    except Exception as e:
        logger.error(f"Erro na transcrição: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/transcribe/youtube/sync")
async def transcribe_youtube_sync(
    youtube_url: str,
    model_type: ModelType = Query(ModelType.WHISPER_LOCAL),
    language: Optional[str] = Query(None),
    output_format: str = Query("txt"),
    include_timestamps: bool = Query(False)
):
    """
    Transcreve um vídeo do YouTube de forma síncrona
    """
    try:
        logger.info(f"Iniciando transcrição do YouTube: {youtube_url}")
        
        transcriber = VideoTranscriber(model_type)
        result = await transcriber.transcribe_youtube(youtube_url, language)
        
        # Gerar nome do arquivo baseado no ID do vídeo
        video_id = youtube_url.split("v=")[-1].split("&")[0] if "v=" in youtube_url else "youtube_video"
        filename_base = f"youtube_{video_id}"
        
        if output_format == "srt" and result.segments:
            content = OutputFormatter.format_srt(result.segments)
            filename = f"{filename_base}.srt"
            content_type = "application/x-subrip"
        elif output_format == "json":
            content = OutputFormatter.format_json(result)
            filename = f"{filename_base}.json"
            content_type = "application/json"
        else:
            content = OutputFormatter.format_txt(result, include_timestamps)
            filename = f"{filename_base}.txt"
            content_type = "text/plain"
        
        return JSONResponse({
            "filename": filename,
            "content": content,
            "language": result.language,
            "content_type": content_type
        })
        
    except Exception as e:
        logger.error(f"Erro na transcrição YouTube: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """
    Health check da API
    """
    return {
        "status": "healthy", 
        "version": "1.0.0",
        "service": "video-transcriber-api"
    }

@app.get("/")
async def root():
    """
    Endpoint raiz com informações da API
    """
    return {
        "message": "Video Transcriber API",
        "version": "1.0.0",
        "endpoints": {
            "docs": "/docs",
            "health": "/health",
            "transcribe_upload": "/transcribe/upload/sync",
            "transcribe_youtube": "/transcribe/youtube/sync"
        }
    }

# ✅ GARANTIR QUE A VARIÁVEL app ESTÁ DEFINIDA
# Esta linha é CRUCIAL para o uvicorn encontrar a app
app = app

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)