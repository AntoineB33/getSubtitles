import whisper
import os
import datetime

def format_timestamp(seconds: float):
    """
    Converts seconds to the SRT timestamp format (HH:MM:SS,mmm).
    """
    td = datetime.timedelta(seconds=seconds)
    # Convert timedelta to string (roughly HH:MM:SS.micros)
    # We slice to keep only 3 digits for milliseconds
    # SRT format requires comma for milliseconds, not dot.
    
    # Handle the formatting manually to ensure leading zeros and comma
    total_seconds = int(seconds)
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    secs = total_seconds % 60
    millis = int((seconds - total_seconds) * 1000)
    
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"

def generate_srt(video_path, output_srt_path, model_size="medium"):
    """
    Transcribes video audio to SRT format using OpenAI Whisper.
    
    Args:
        video_path (str): Path to the .rmvb file.
        output_srt_path (str): Path to save the .srt file.
        model_size (str): Whisper model size ('tiny', 'base', 'small', 'medium', 'large').
                          'medium' or 'large' is recommended for Japanese.
    """
    print(f"Loading Whisper model '{model_size}'... (this may take a moment)")
    model = whisper.load_model(model_size)

    print(f"Transcribing '{video_path}'... This may take a while depending on video length.")
    # We specify language='ja' to ensure it focuses on Japanese, 
    # though it can auto-detect.
    result = model.transcribe(video_path, language="ja")
    
    segments = result['segments']
    
    print(f"Writing subtitles to '{output_srt_path}'...")
    with open(output_srt_path, "w", encoding="utf-8") as srt_file:
        for i, segment in enumerate(segments, start=1):
            start_time = format_timestamp(segment['start'])
            end_time = format_timestamp(segment['end'])
            text = segment['text'].strip()
            
            # SRT Format:
            # Index
            # Start --> End
            # Text
            # (Empty Line)
            srt_file.write(f"{i}\n")
            srt_file.write(f"{start_time} --> {end_time}\n")
            srt_file.write(f"{text}\n\n")
            
    print("Done!")

if __name__ == "__main__":
    # --- Configuration ---
    VIDEO_FILE = "movie.rmvb" # Replace with your file name
    OUTPUT_FILE = "movie.srt"
    
    if os.path.exists(VIDEO_FILE):
        generate_srt(VIDEO_FILE, OUTPUT_FILE, model_size="medium")
    else:
        print(f"Error: File '{VIDEO_FILE}' not found.")