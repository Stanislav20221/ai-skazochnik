from pathlib import Path

from django.conf import settings
from moviepy import ImageClip, AudioFileClip, concatenate_videoclips


def create_tale_video(tale):
    scenes = tale.scenes.filter(image_file__isnull=False).order_by('number')

    if not scenes.exists():
        raise ValueError('У сказки нет иллюстраций для видео.')

    if not tale.audio_file:
        raise ValueError('У сказки нет озвучки.')

    video_dir = Path(settings.MEDIA_ROOT) / 'videos'
    video_dir.mkdir(parents=True, exist_ok=True)

    output_path = video_dir / f'tale_{tale.id}.mp4'

    audio_path = Path(settings.MEDIA_ROOT) / tale.audio_file.name
    audio_clip = AudioFileClip(str(audio_path))

    duration_per_scene = audio_clip.duration / scenes.count()

    clips = []

    for scene in scenes:
        image_path = Path(settings.MEDIA_ROOT) / scene.image_file.name

        clip = (
            ImageClip(str(image_path))
            .with_duration(duration_per_scene)
            .resized(height=720)
            .with_fps(24)
        )

        clips.append(clip)

    video = concatenate_videoclips(clips, method='compose')
    video = video.with_audio(audio_clip)

    video.write_videofile(
        str(output_path),
        codec='libx264',
        audio_codec='aac',
        fps=24
    )

    tale.video_file = f'videos/tale_{tale.id}.mp4'
    tale.save()

    audio_clip.close()
    video.close()

    return tale.video_file