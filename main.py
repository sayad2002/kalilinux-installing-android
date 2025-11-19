from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
import os
from gtts import gTTS
from moviepy.editor import VideoFileClip, TextClip, CompositeVideoClip, AudioFileClip
import tempfile

app = FastAPI(title="AI Video Creator", description="Free AI-powered video creation from text")

class VideoRequest(BaseModel):
    text: str
    voice: str = "en"  # Language code for gTTS

@app.post("/generate-video")
async def generate_video(request: VideoRequest):
    try:
        # Create temporary directory for files
        with tempfile.TemporaryDirectory() as temp_dir:
            # Generate speech
            tts = gTTS(text=request.text, lang=request.voice, slow=False)
            audio_path = os.path.join(temp_dir, "speech.mp3")
            tts.save(audio_path)

            # Get audio duration
            audio_clip = AudioFileClip(audio_path)
            duration = audio_clip.duration

            # Create text clip
            text_clip = TextClip(request.text, fontsize=70, color='white', bg_color='black', size=(1280, 720))
            text_clip = text_clip.set_position('center').set_duration(duration)

            # Create background (solid color for simplicity)
            from moviepy.editor import ColorClip
            background = ColorClip(size=(1280, 720), color=(0, 0, 0), duration=duration)

            # Combine clips
            video = CompositeVideoClip([background, text_clip])
            video = video.set_audio(audio_clip)

            # Export video
            video_path = os.path.join(temp_dir, "output.mp4")
            video.write_videofile(video_path, fps=24, codec="libx264", audio_codec="aac", verbose=False, logger=None)

            # Return file response
            return FileResponse(video_path, media_type='video/mp4', filename="generated_video.mp4")

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Video generation failed: {str(e)}")

@app.get("/")
async def root():
    return {"message": "AI Video Creator API", "status": "running"}