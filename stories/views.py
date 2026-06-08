import os
import json
import requests
from .video_services import create_tale_video
from django.shortcuts import render, redirect, get_object_or_404
from .models import FairyTale, FairyTaleScene
from django.contrib import messages
from pathlib import Path
from django.conf import settings
from pathlib import Path
import requests
def home(request):
    if request.method == 'POST':
        selected_heroes = request.POST.getlist('heroes')
        age_group = request.POST.get('age_group', '')
        moral = request.POST.get('moral', '')

        if not selected_heroes:
            return render(request, 'stories/home.html', {
                'error': 'Выберите хотя бы одного героя.'
            })

        try:
            response = requests.post(
                'http://127.0.0.1:5000/generate-fairy-tale',
                json={
                    'heroes': selected_heroes,
                    'age_group': age_group,
                    'moral': moral,
                },
                timeout=120
            )

            if response.status_code != 200:
                return render(request, 'stories/home.html', {
                    'error': f'FastAPI вернул ошибку: {response.status_code}'
                })

            data = response.json()

            if 'result' not in data:
                return render(request, 'stories/home.html', {
                    'error': 'FastAPI вернул ответ без поля result.'
                })

            fairy_tale_data = json.loads(data['result'])

        except requests.exceptions.ConnectionError:
            return render(request, 'stories/home.html', {
                'error': 'FastAPI не запущен. Запусти сервер на порту 5000.'
            })

        except requests.exceptions.Timeout:
            return render(request, 'stories/home.html', {
                'error': 'FastAPI слишком долго отвечает. Попробуй ещё раз.'
            })

        except json.JSONDecodeError:
            return render(request, 'stories/home.html', {
                'error': 'Не удалось разобрать JSON от модели.'
            })

        except Exception as e:
            return render(request, 'stories/home.html', {
                'error': f'Неожиданная ошибка: {e}'
            })

        fairy_tale = FairyTale.objects.create(
            title=fairy_tale_data['title'],
            heroes=', '.join(selected_heroes),
            age_group=age_group,
            moral=moral,
            story_text=fairy_tale_data['story_text'],
        )

        for scene_data in fairy_tale_data.get('scenes', []):
            FairyTaleScene.objects.create(
                fairy_tale=fairy_tale,
                number=scene_data.get('number', 0),
                title=scene_data.get('title', ''),
                description=scene_data.get('description', ''),
                dialogue=scene_data.get('dialogue', ''),
                video_prompt=scene_data.get('video_prompt', ''),
            )

        request.session['fairy_tale_id'] = fairy_tale.id

        return redirect('home')

    fairy_tale = None
    scenes = []

    fairy_tale_id = request.session.get('fairy_tale_id')

    if fairy_tale_id:
        fairy_tale = FairyTale.objects.filter(id=fairy_tale_id).first()

        if fairy_tale:
            scenes = fairy_tale.scenes.all()

    context = {
        'fairy_tale': fairy_tale,
        'scenes': scenes,
    }

    return render(request, 'stories/home.html', context)

def tale_list(request):
    tales = FairyTale.objects.all()

    return render(request, 'stories/tale_list.html', {
        'tales': tales
    })


def tale_detail(request, tale_id):
    tale = get_object_or_404(FairyTale, id=tale_id)
    scenes = tale.scenes.all()

    return render(request, 'stories/tale_detail.html', {
        'tale': tale,
        'scenes': scenes
    })
def generate_tale_audio(request, tale_id):
    tale = get_object_or_404(FairyTale, id=tale_id)

    if request.method == 'POST':
        tone = request.POST.get('tone', 'добрая сказочная тональность')

        try:
            response = requests.post(
                'http://127.0.0.1:5000/generate-audio',
                json={
                    'text': tale.story_text,
                    'tone': tone,
                },
                timeout=180
            )

            if response.status_code != 200:
                return render(request, 'stories/tale_detail.html', {
                    'tale': tale,
                    'scenes': tale.scenes.all(),
                    'error': f'FastAPI вернул ошибку: {response.status_code}'
                })

            data = response.json()
            audio_path = data.get('audio_path')

            if not audio_path:
                return render(request, 'stories/tale_detail.html', {
                    'tale': tale,
                    'scenes': tale.scenes.all(),
                    'error': 'FastAPI не вернул путь к аудиофайлу.'
                })

            tale.audio_file = audio_path
            tale.voice_tone = tone
            tale.save()

        except requests.exceptions.ConnectionError:
            return render(request, 'stories/tale_detail.html', {
                'tale': tale,
                'scenes': tale.scenes.all(),
                'error': 'FastAPI не запущен. Запусти сервер на порту 5000.'
            })

        except requests.exceptions.Timeout:
            return render(request, 'stories/tale_detail.html', {
                'tale': tale,
                'scenes': tale.scenes.all(),
                'error': 'Озвучка создаётся слишком долго. Попробуй ещё раз.'
            })

        except Exception as e:
            return render(request, 'stories/tale_detail.html', {
                'tale': tale,
                'scenes': tale.scenes.all(),
                'error': f'Ошибка при создании озвучки: {e}'
            })

    return redirect('tale_detail', tale_id=tale.id)

def generate_scene_image(request, scene_id):
    scene = get_object_or_404(FairyTaleScene, id=scene_id)
    tale = scene.fairy_tale

    if request.method == 'POST':
        try:
            response = requests.post(
                'http://127.0.0.1:5000/generate-scene-image',
                json={
                    'prompt': scene.video_prompt
                },
                timeout=180
            )

            if response.status_code != 200:
                return render(request, 'stories/tale_detail.html', {
                    'tale': tale,
                    'scenes': tale.scenes.all(),
                    'error': f'FastAPI вернул ошибку: {response.status_code}'
                })

            data = response.json()
            image_path = data.get('image_path')

            if not image_path:
                return render(request, 'stories/tale_detail.html', {
                    'tale': tale,
                    'scenes': tale.scenes.all(),
                    'error': 'FastAPI не вернул путь к изображению.'
                })

            scene.image_file = image_path
            scene.save()

        except requests.exceptions.ConnectionError:
            return render(request, 'stories/tale_detail.html', {
                'tale': tale,
                'scenes': tale.scenes.all(),
                'error': 'FastAPI не запущен. Запусти сервер на порту 5000.'
            })

        except requests.exceptions.Timeout:
            return render(request, 'stories/tale_detail.html', {
                'tale': tale,
                'scenes': tale.scenes.all(),
                'error': 'Изображение создаётся слишком долго. Попробуй ещё раз.'
            })

        except Exception as e:
            return render(request, 'stories/tale_detail.html', {
                'tale': tale,
                'scenes': tale.scenes.all(),
                'error': f'Ошибка при создании изображения: {e}'
            })

    return redirect('tale_detail', tale_id=tale.id)

def generate_tale_video(request, tale_id):
    tale = get_object_or_404(FairyTale, id=tale_id)

    try:
        create_tale_video(tale)

    except Exception as e:
        return render(request, 'stories/tale_detail.html', {
            'tale': tale,
            'scenes': tale.scenes.all(),
            'error': f'Ошибка создания видео: {e}'
        })

    return redirect('tale_detail', tale_id=tale.id)
def generate_scene_video(request, scene_id):
    scene = get_object_or_404(FairyTaleScene, id=scene_id)

    response = requests.post(
        "http://127.0.0.1:5000/kling-video",
        json={
            "image_url": request.build_absolute_uri(
                scene.image_file.url
            ),
            "prompt": scene.video_prompt
        },
        timeout=180
    )

    data = response.json()

    scene.models_lab_request_id = str(data["id"])
    scene.save()

    messages.success(
        request,
        "Генерация видео запущена"
    )

    return redirect(
        'scene_detail',
        scene_id=scene.id
    )
def check_scene_video(request, scene_id):
    scene = get_object_or_404(
        FairyTaleScene,
        id=scene_id
    )

    response = requests.post(
        "http://127.0.0.1:5000/kling-fetch",
        json={
            "request_id": int(
                scene.models_lab_request_id
            )
        }
    )

    data = response.json()

def generate_scene_video(request, scene_id):
    scene = get_object_or_404(FairyTaleScene, id=scene_id)
    tale = scene.fairy_tale

    if not scene.image_file:
        messages.error(request, 'Сначала создай иллюстрацию для сцены.')
        return redirect('tale_detail', tale_id=tale.id)

    image_url = request.build_absolute_uri(scene.image_file.url)

    try:
        response = requests.post(
            'http://127.0.0.1:5000/kling-video',
            json={
                'image_url': image_url,
                'prompt': scene.video_prompt,
            },
            timeout=180
        )

        data = response.json()
        text_data = json.loads(data.get('text', '{}'))
        messages.info(request, f'Ответ ModelsLab: {text_data}')
        request_id = text_data.get('id')

        if not request_id:
            messages.error(request, f'ModelsLab не вернул ID задачи: {data}')
            return redirect('tale_detail', tale_id=tale.id)

        scene.models_lab_request_id = str(request_id)
        scene.save()

        messages.success(request, 'Генерация видео сцены запущена. Подожди около минуты и нажми "Проверить видео".')

    except Exception as e:
        messages.error(request, f'Ошибка запуска видео: {e}')

    return redirect('tale_detail', tale_id=tale.id)

def check_scene_video(request, scene_id):
    scene = get_object_or_404(FairyTaleScene, id=scene_id)
    tale = scene.fairy_tale

    if not scene.models_lab_request_id:
        messages.error(request, 'Сначала запусти генерацию видео.')
        return redirect('tale_detail', tale_id=tale.id)

    try:
        response = requests.post(
            'http://127.0.0.1:5000/kling-fetch',
            json={
                'request_id': int(scene.models_lab_request_id),
            },
            timeout=180
        )

        data = response.json()
        text_data = json.loads(data.get('text', '{}'))
        messages.info(request, f'Проверка ModelsLab: {text_data}')
        if text_data.get('status') != 'success':
            messages.warning(request, 'Видео ещё не готово. Попробуй проверить позже.')
            return redirect('tale_detail', tale_id=tale.id)

        output = text_data.get('output', [])

        if not output:
            messages.error(request, 'ModelsLab не вернул ссылку на видео.')
            return redirect('tale_detail', tale_id=tale.id)

        video_url = output[0]

        video_response = requests.get(video_url, timeout=180)

        video_dir = Path(settings.MEDIA_ROOT) / 'scene_videos'
        video_dir.mkdir(parents=True, exist_ok=True)

        file_name = f'scene_{scene.id}.mp4'
        file_path = video_dir / file_name

        with open(file_path, 'wb') as file:
            file.write(video_response.content)

        scene.scene_video_file = f'scene_videos/{file_name}'
        scene.save()

        messages.success(request, 'Видео сцены готово и сохранено.')

    except Exception as e:
        messages.error(request, f'Ошибка проверки видео: {e}')

    return redirect('tale_detail', tale_id=tale.id)    
def generate_scene_audio(request, scene_id):
    scene = get_object_or_404(FairyTaleScene, id=scene_id)
    tale = scene.fairy_tale

    try:
        response = requests.post(
            "http://127.0.0.1:5000/generate-scene-audio",
            json={
                "text": scene.dialogue,
                "tone": "живой диалог персонажей детского мультфильма"
            },
            timeout=300
        )

        data = response.json()

        audio_path = data.get("scene_audio_path")

        if not audio_path:
            messages.error(
                request,
                f"Ошибка генерации озвучки: {data}"
            )
            return redirect("tale_detail", tale_id=tale.id)

        scene.scene_audio_file = audio_path
        scene.save()

        messages.success(
            request,
            "Озвучка сцены успешно создана."
        )

    except Exception as e:
        messages.error(
            request,
            f"Ошибка генерации озвучки: {e}"
        )

    return redirect("tale_detail", tale_id=tale.id)
def merge_scene_video(request, scene_id):
    scene = get_object_or_404(FairyTaleScene, id=scene_id)
    tale = scene.fairy_tale

    if not scene.scene_video_file:
        messages.error(request, 'Сначала создай видео сцены.')
        return redirect('tale_detail', tale_id=tale.id)

    if not scene.scene_audio_file:
        messages.error(request, 'Сначала создай озвучку сцены.')
        return redirect('tale_detail', tale_id=tale.id)

    try:
        response = requests.post(
            'http://127.0.0.1:5000/merge-scene-video',
            json={
                'video_path': scene.scene_video_file.name,
                'audio_path': scene.scene_audio_file.name,
            },
            timeout=300
        )

        data = response.json()

        if data.get('status') != 'success':
            messages.error(request, f"Ошибка объединения: {data}")
            return redirect('tale_detail', tale_id=tale.id)

        scene.scene_final_video = data.get('video_path')
        scene.save()

        messages.success(request, 'Видео сцены со звуком готово.')

    except Exception as e:
        messages.error(request, f'Ошибка объединения видео и аудио: {e}')

    return redirect('tale_detail', tale_id=tale.id)

def generate_tale_video(request, tale_id):
    tale = get_object_or_404(FairyTale, id=tale_id)

    scenes = tale.scenes.order_by('number')

    video_paths = []

    for scene in scenes:
        if not scene.scene_final_video:
            messages.error(
                request,
                f'Сцена {scene.number} ещё не имеет финального видео.'
            )
            return redirect('tale_detail', tale_id=tale.id)

        video_paths.append(scene.scene_final_video.name)

    try:
        response = requests.post(
            'http://127.0.0.1:5000/merge-cartoon',
            json={
                'video_paths': video_paths
            },
            timeout=600
        )

        data = response.json()

        if data.get('status') != 'success':
            messages.error(
                request,
                f'Ошибка сборки мультфильма: {data}'
            )
            return redirect('tale_detail', tale_id=tale.id)

        tale.video_file = data.get('video_path')
        tale.save()

        messages.success(
            request,
            'Мультфильм успешно собран.'
        )

    except Exception as e:
        messages.error(
            request,
            f'Ошибка: {e}'
        )

    return redirect('tale_detail', tale_id=tale.id)