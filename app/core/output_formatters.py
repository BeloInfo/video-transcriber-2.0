from typing import List, Dict
from datetime import timedelta
import json

class OutputFormatter:
    @staticmethod
    def format_txt(transcription_result, include_timestamps: bool = False) -> str:
        if include_timestamps and transcription_result.segments:
            lines = []
            for segment in transcription_result.segments:
                start = timedelta(seconds=int(segment['start']))
                end = timedelta(seconds=int(segment['end']))
                lines.append(f"[{start} - {end}] {segment['text']}")
            return "\n".join(lines)
        return transcription_result.text
    
    @staticmethod
    def format_srt(segments: List[Dict]) -> str:
        srt_content = []
        for i, segment in enumerate(segments, 1):
            start = timedelta(seconds=segment['start'])
            end = timedelta(seconds=segment['end'])
            
            srt_content.append(f"{i}")
            srt_content.append(f"{start}.000 --> {end}.000")
            srt_content.append(segment['text'])
            srt_content.append("")
        
        return "\n".join(srt_content)
    
    @staticmethod
    def format_json(transcription_result) -> str:
        return json.dumps({
            "text": transcription_result.text,
            "language": transcription_result.language,
            "segments": transcription_result.segments
        }, ensure_ascii=False, indent=2)