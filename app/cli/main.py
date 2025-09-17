import argparse
import asyncio
from pathlib import Path
from app.core.transcriber import VideoTranscriber
from app.core.config import ModelType
from app.core.output_formatters import OutputFormatter

async def main():
    parser = argparse.ArgumentParser(description="Transcrição de Vídeos")
    parser.add_argument("source", help="URL do YouTube ou caminho do arquivo")
    parser.add_argument("--model", choices=["whisper", "openai", "google"], 
                       default="whisper", help="Modelo de transcrição")
    parser.add_argument("--language", help="Idioma do áudio (en, pt, etc.)")
    parser.add_argument("--output", "-o", help="Arquivo de saída")
    parser.add_argument("--format", choices=["txt", "srt", "json"], 
                       default="txt", help="Formato de saída")
    parser.add_argument("--timestamps", action="store_true", 
                       help="Incluir timestamps")
    
    args = parser.parse_args()
    
    try:
        model_type = ModelType.WHISPER_LOCAL
        if args.model == "openai":
            model_type = ModelType.OPENAI
        elif args.model == "google":
            model_type = ModelType.GOOGLE
        
        transcriber = VideoTranscriber(model_type)
        
        if args.source.startswith(('http://', 'https://')):
            result = await transcriber.transcribe_youtube(args.source, args.language)
        else:
            result = await transcriber.transcribe_file(args.source, args.language)
        
        # Salvar resultado
        if args.output:
            output_path = Path(args.output)
            with open(output_path, 'w', encoding='utf-8') as f:
                if args.format == "srt" and result.segments:
                    f.write(OutputFormatter.format_srt(result.segments))
                elif args.format == "json":
                    f.write(OutputFormatter.format_json(result))
                else:
                    f.write(OutputFormatter.format_txt(result, args.timestamps))
            
            print(f"Transcrição salva em: {output_path}")
        else:
            print(OutputFormatter.format_txt(result, args.timestamps))
            
    except Exception as e:
        print(f"Erro: {e}")

if __name__ == "__main__":
    asyncio.run(main())