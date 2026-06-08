import os
import base64
import subprocess
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel
from openai import OpenAI
from pathlib import Path
from uuid import uuid4
from pydantic import BaseModel
import requests
import time
import os
import re
load_dotenv()

app = FastAPI()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)
BASE_DIR = Path(__file__).resolve().parent.parent

MEDIA_DIR = BASE_DIR / "media"

AUDIO_DIR = MEDIA_DIR / "audio"
IMAGE_DIR = MEDIA_DIR / "scene_images"
SCENE_VIDEO_DIR = MEDIA_DIR / "scene_videos"
SCENE_AUDIO_DIR = MEDIA_DIR / "scene_audio"
SCENE_FINAL_VIDEO_DIR = MEDIA_DIR / "scene_final_videos"
CARTOON_DIR = MEDIA_DIR / "cartoons"

AUDIO_DIR.mkdir(parents=True, exist_ok=True)
IMAGE_DIR.mkdir(parents=True, exist_ok=True)
SCENE_VIDEO_DIR.mkdir(parents=True, exist_ok=True)
SCENE_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
SCENE_FINAL_VIDEO_DIR.mkdir(parents=True, exist_ok=True)
CARTOON_DIR.mkdir(parents=True, exist_ok=True)
class FairyTaleRequest(BaseModel):
    heroes: list[str]
    age_group: str
    moral: str

class AudioRequest(BaseModel):
    text: str
    tone: str = "добрая сказочная тональность"

class ImageRequest(BaseModel):
    prompt: str

class SceneAudioRequest(BaseModel):
    text: str
    tone: str = "живой диалог персонажей детского мультфильма"

class MergeSceneRequest(BaseModel):
    video_path: str
    audio_path: str
class CartoonRequest(BaseModel):
    video_paths: list[str]

@app.post("/generate-audio")
def generate_audio(data: AudioRequest):
    filename = f"{uuid4()}.mp3"
    audio_path = AUDIO_DIR / filename

    with client.audio.speech.with_streaming_response.create(
        model="gpt-4o-mini-tts",
        voice="coral",
        input=data.text,
        instructions=f"Озвучь текст на русском языке. Тональность: {data.tone}. Голос должен быть мягким, выразительным и подходящим для детской сказки.",
    ) as response:
        response.stream_to_file(audio_path)

    return {
        "audio_path": f"audio/{filename}"
    }

@app.post("/generate-fairy-tale")
def generate_fairy_tale(data: FairyTaleRequest):
    heroes_text = ", ".join(data.heroes)

    prompt = f"""
    Напиши детскую сказку на русском языке.

    Герои: {heroes_text}
    Возраст ребёнка: {data.age_group}
    Мораль сказки: {data.moral}

    Верни результат строго в JSON:

    {{
    "title": "...",
    "story_text": "...",
    "scenes": [
        {{
        "number": 1,
        "title": "...",
        "description": "...",
        "dialogue": "Лиса: ...",
        "video_prompt": "..."
        }}
    ]
    }}

    Требования:

    1. Сделай 10-15 коротких сцен.
    2. В каждой сцене должен говорить только ОДИН персонаж.
    3. В поле dialogue должна быть только одна реплика одного персонажа.
    4. Формат dialogue:
    Лиса: текст реплики
    или
    Волк: текст реплики
    или
    Заяц: текст реплики

    5. Не делай в одной сцене несколько говорящих персонажей.
    6. Не добавляй в dialogue слова:
    "сказала", "ответил", "спросил".
    7. Реплика должна быть короткой: 1-2 предложения.
    8. video_prompt должен быть на английском языке.
    9. video_prompt должен указывать только одного говорящего персонажа.
    10. Если говорит Лиса, напиши:
    "Fox is the only speaking character, moving her mouth."
    11. Если говорит Волк, напиши:
    "Wolf is the only speaking character, moving his mouth."
    12. Если говорит Заяц, напиши:
    "Rabbit is the only speaking character, moving his mouth."
    13. Остальные персонажи могут слушать, улыбаться, кивать, но не должны говорить и не должны двигать ртом.
    14. Каждая сцена должна содержать только одного говорящего персонажа.
    15. Реплика должна состоять максимум из 10-15 слов.
    16. Говорящий персонаж начинает говорить сразу в начале сцены.
    17. Реплика должна занимать почти всю длительность сцены.
    18. Остальные персонажи могут присутствовать в кадре, но не должны говорить.
    19. Остальные персонажи не должны открывать рот.
    20. Не делай диалогов из нескольких персонажей в одной сцене.
    21. Делай больше коротких сцен вместо одной длинной.
    22. The speaking character begins speaking immediately from the first second of the scene.
    23. The speaking character continues speaking for the entire scene.
    24. Other characters keep their mouths closed.
    25. No other character is allowed to speak.
    26. Mouth movement should be continuous and natural for a single short sentence.
    27. Все сцены должны быть логически связаны между собой.
    28. Не меняй локацию резко без объяснения.
    29. Если герои переходят в новое место, сначала создай короткую переходную сцену.
    30. В description каждой сцены укажи, где находятся герои и как они туда попали.
    31. video_prompt должен сохранять continuity: same forest path, same bridge, same meadow, same character positions when possible.
    32. Каждая следующая сцена должна начинаться там, где закончилась предыдущая, или объяснять переход.
    Плохой переход:
    Сцена 1: герои у ручья.
    Сцена 2: герои внезапно в пещере.

    Хороший переход:
    Сцена 1: герои у ручья.
    Сцена 2: герои идут по лесной тропинке от ручья к пещере.
    Сцена 3: герои подходят ко входу в пещеру.
    Персонажи должны выглядеть одинаково во всех сценах.

    Используй постоянные описания:

    Лиса: рыжая пушистая лиса, белая грудка, зелёные глаза, маленький синий бантик на шее.
    Волк: серый добрый волк, светлая морда, синие глаза, коричневый жилет.
    Заяц: маленький белый заяц, длинные уши, голубые глаза, красный шарфик.

    В каждый video_prompt обязательно добавляй эти описания персонажей, если персонаж присутствует в сцене.
    Не меняй одежду, цвет шерсти, размер, аксессуары и стиль персонажей между сценами.
    Пример:

    dialogue:
    Лиса: Давайте построим мост вместе!

    video_prompt:
    A kind children cartoon scene in a colorful forest. Fox is the only speaking character. Fox begins speaking immediately from the first second of the scene and continues speaking naturally for the entire scene. Fox moves her mouth continuously while speaking one short sentence. Wolf and Rabbit listen quietly, smiling and nodding, keeping their mouths closed. Character consistency is very important.
Use the same character design in every scene.
Do not change fur color, clothes, accessories, face shape, or body size.
    """

    response = client.responses.create(
        model="gpt-5.5",
        input=prompt,
    )

    return {
        "result": response.output_text
    }

@app.post("/generate-scene-image")
def generate_scene_image(data: ImageRequest):
    filename = f"{uuid4()}.png"
    image_path = IMAGE_DIR / filename

    try:
        result = client.images.generate(
            model="gpt-image-1",
            prompt=data.prompt,
            size="1024x1024",
            timeout=180,
        )

        image_base64 = result.data[0].b64_json
        image_bytes = base64.b64decode(image_base64)

        with open(image_path, "wb") as file:
            file.write(image_bytes)

        return {
            "image_path": f"scene_images/{filename}"
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
    
class AnimateSceneRequest(BaseModel):
    image_url: str
    prompt: str

@app.post("/animate-scene")
def animate_scene(data: AnimateSceneRequest):

    api_key = os.getenv("LUMA_API_KEY")

    headers = {
        "accept": "application/json",
        "authorization": f"Bearer {api_key}",
        "content-type": "application/json",
    }

    payload = {
        "prompt": data.prompt,
        "model": "ray-2",
        "keyframes": {
            "frame0": {
                "type": "image",
                "url": data.image_url
            }
        }
    }

    response = requests.post(
        "https://api.lumalabs.ai/dream-machine/v1/generations",
        headers=headers,
        json=payload,
        timeout=120
    )
    return {
        "status_code": response.status_code,
        "response": response.json()
    }
@app.get("/check-luma-key")
def check_luma_key():
    key = os.getenv("LUMA_API_KEY")

    return {
        "exists": bool(key),
        "length": len(key) if key else 0,
        "start": key[:10] if key else "",
    }
@app.get("/check-luma-auth")
def check_luma_auth():
    api_key = os.getenv("LUMA_API_KEY")

    headers = {
        "accept": "application/json",
        "authorization": f"Bearer {api_key}",
    }

    response = requests.get(
        "https://api.lumalabs.ai/dream-machine/v1/credits",
        headers=headers,
        timeout=30
    )

    return {
        "status_code": response.status_code,
        "text": response.text
    }
@app.get("/check-modelslab-key")
def check_modelslab_key():
    key = os.getenv("MODELSLAB_API_KEY")

    return {
        "exists": bool(key),
        "length": len(key) if key else 0,
        "start": key[:6] if key else ""
    }
class KlingRequest(BaseModel):
    image_url: str
    prompt: str


@app.post("/kling-video")
def kling_video(data: KlingRequest):

    api_key = os.getenv("MODELSLAB_API_KEY")

    payload = {
        "key": api_key,
        "model_id": "kling-v3-i2v",
        "prompt": data.prompt,
        "init_image": data.image_url
    }

    response = requests.post(
        "https://modelslab.com/api/v7/video-fusion/image-to-video",
        json=payload,
        timeout=180
    )

    return {
        "status_code": response.status_code,
        "text": response.text
    }
class ModelsLabFetchRequest(BaseModel):
    request_id: int


@app.post("/kling-fetch")
def kling_fetch(data: ModelsLabFetchRequest):

    api_key = os.getenv("MODELSLAB_API_KEY")

    try:
        response = requests.post(
            f"https://modelslab.com/api/v7/video-fusion/fetch/{data.request_id}",
            json={"key": api_key},
            timeout=120,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "Mozilla/5.0",
            }
        )

        return {
            "status_code": response.status_code,
            "text": response.text
        }

    except Exception as e:
        return {
            "error": str(e)
        }
class KlingAnimateRequest(BaseModel):
    image_url: str
    prompt: str


@app.post("/kling-animate-scene")
def kling_animate_scene(data: KlingAnimateRequest):
    api_key = os.getenv("MODELSLAB_API_KEY")

    payload = {
        "key": api_key,
        "model_id": "kling-v3-i2v",
        "prompt": data.prompt,
        "init_image": data.image_url,
        "webhook": None,
        "track_id": None,
    }
    try:
        create_response = requests.post(
            "https://modelslab.com/api/v7/video-fusion/image-to-video",
            json=payload,
            timeout=180,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "Mozilla/5.0",
            }
        )
    except Exception as e:
        return {
            "status": "error",
            "step": "create_request",
            "error": str(e)
        }
    create_data = create_response.json()

    if create_data.get("status") not in ["processing", "success"]:
        return {
            "status": "error",
            "step": "create",
            "response": create_data
        }

    request_id = create_data.get("id")

    if create_data.get("status") == "success" and create_data.get("output"):
        video_url = create_data["output"][0]
    else:
        video_url = None

        for _ in range(30):
            time.sleep(5)

            fetch_response = requests.post(
                f"https://modelslab.com/api/v7/video-fusion/fetch/{request_id}",
                json={"key": api_key},
                timeout=120,
                headers={
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                    "User-Agent": "Mozilla/5.0",
                }
            )

            fetch_data = fetch_response.json()

            if fetch_data.get("status") == "success" and fetch_data.get("output"):
                video_url = fetch_data["output"][0]
                break

            if fetch_data.get("status") == "error":
                return {
                    "status": "error",
                    "step": "fetch",
                    "response": fetch_data
                }

        if not video_url:
            return {
                "status": "error",
                "message": "Видео не успело сгенерироваться."
            }

    filename = f"{uuid4()}.mp4"
    output_path = SCENE_VIDEO_DIR / filename

    video_response = requests.get(video_url, timeout=180)

    with open(output_path, "wb") as file:
        file.write(video_response.content)

    return {
        "status": "success",
        "scene_video_path": f"scene_videos/{filename}",
        "source_video_url": video_url
    }    
@app.post("/generate-scene-audio")
def generate_scene_audio(data: SceneAudioRequest):
    filename = f"{uuid4()}.mp3"
    audio_path = SCENE_AUDIO_DIR / filename
    clean_text = re.sub(
        r'^\s*[А-Яа-яA-Za-zЁё]+:\s*',
        '',
        data.text,
        flags=re.MULTILINE
    )
    with client.audio.speech.with_streaming_response.create(
        model="gpt-4o-mini-tts",
        voice="coral",
        input=clean_text,
        instructions=(
            "Озвучь только реплики персонажей на русском языке. "
            "Не произноси имена персонажей как часть текста. "
            "Имена перед двоеточием используй только как указание, кто говорит. "
            "Если строка начинается с 'Лиса:', говори только текст после двоеточия. "
            "Если строка начинается с 'Волк:', говори только текст после двоеточия. "
            "Если строка начинается с 'Заяц:', говори только текст после двоеточия. "
            "Не добавляй дикторский текст. "
            "Не говори фразы 'Лиса сказала', 'Волк ответил', 'Заяц спросил'. "
            "Читай выразительно, как диалог персонажей детского мультфильма. "
            "Делай небольшие паузы между репликами."
        ),
    ) as response:
        response.stream_to_file(audio_path)

    return {
        "scene_audio_path": f"scene_audio/{filename}"
    }
def get_audio_duration(audio_file):
    command = [
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(audio_file)
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    return float(result.stdout.strip())
@app.post("/merge-scene-video")
def merge_scene_video(data: MergeSceneRequest):

    video_file = MEDIA_DIR / data.video_path
    audio_file = MEDIA_DIR / data.audio_path

    filename = f"{uuid4()}.mp4"
    output_file = SCENE_FINAL_VIDEO_DIR / filename

    command = [
        "ffmpeg",
        "-y",

        "-stream_loop", "-1",
        "-i", str(video_file),

        "-i", str(audio_file),

        "-map", "0:v:0",
        "-map", "1:a:0",

        "-c:v", "libx264",
        "-c:a", "aac",

        "-t", str(get_audio_duration(audio_file)),

        str(output_file)
    ]
    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        return {
            "status": "error",
            "message": result.stderr
        }

    return {
        "status": "success",
        "video_path": f"scene_final_videos/{filename}"
    }
@app.post("/merge-cartoon")
def merge_cartoon(data: CartoonRequest):

    concat_file = CARTOON_DIR / "concat.txt"

    with open(concat_file, "w", encoding="utf-8") as f:
        for video_path in data.video_paths:
            full_path = MEDIA_DIR / video_path
            f.write(f"file '{full_path.as_posix()}'\n")

    filename = f"{uuid4()}.mp4"
    output_file = CARTOON_DIR / filename

    command = [
        "ffmpeg",
        "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat_file),
        "-c", "copy",
        str(output_file)
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        return {
            "status": "error",
            "message": result.stderr
        }

    return {
        "status": "success",
        "video_path": f"cartoons/{filename}"
    }