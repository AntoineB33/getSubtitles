import whisper
import os
import datetime
from pathlib import Path

# Configuration
INPUT_FOLDER = "place_your_video_here"
MODEL_SIZE = "medium"  # Options: tiny, base, small, medium, large

def format_timestamp(seconds: float):
    """
    Converts seconds to the SRT timestamp format (HH:MM:SS,mmm).
    """
    total_seconds = int(seconds)
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    secs = total_seconds % 60
    millis = int((seconds - total_seconds) * 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"

def generate_srt_from_folder():
    # 1. Check if folder exists
    folder_path = Path(INPUT_FOLDER)
    if not folder_path.exists():
        folder_path.mkdir(parents=True, exist_ok=True)
        print(f"Directory '{INPUT_FOLDER}' did not exist, so I created it.")
        print(f"Please place your .rmvb files inside '{INPUT_FOLDER}' and run the script again.")
        return

    # 2. Find all .rmvb files
    video_files = list(folder_path.glob("*.rmvb"))
    
    if not video_files:
        print(f"No .rmvb files found in '{INPUT_FOLDER}'.")
        return

    print(f"Found {len(video_files)} video(s). Loading Whisper model '{MODEL_SIZE}'...")
    
    # Load model once to save time
    try:
        model = whisper.load_model(MODEL_SIZE)
    except Exception as e:
        print(f"Error loading Whisper model. Make sure ffmpeg is installed. Error: {e}")
        return

    # 3. Process each video
    for index, video_path in enumerate(video_files, start=1):
        # Create the output filename by replacing extension with .srt
        output_srt_path = video_path.with_suffix(".srt")
        
        print(f"[{index}/{len(video_files)}] Processing: {video_path.name}")
        print(f"      -> Saving to: {output_srt_path.name}")

        try:
            # Transcribe
            result = model.transcribe(str(video_path), language="ja")
            segments = result['segments']

            # Write to file
            with open(output_srt_path, "w", encoding="utf-8") as srt_file:
                for i, segment in enumerate(segments, start=1):
                    start = format_timestamp(segment['start'])
                    end = format_timestamp(segment['end'])
                    text = segment['text'].strip()
                    
                    srt_file.write(f"{i}\n")
                    srt_file.write(f"{start} --> {end}\n")
                    srt_file.write(f"{text}\n\n")
            
            print(f"      -> Completed: {output_srt_path.name}")
            
        except Exception as e:
            print(f"      -> Error processing {video_path.name}: {e}")

    print("\nAll tasks finished.")

if __name__ == "__main__":
    generate_srt_from_folder()