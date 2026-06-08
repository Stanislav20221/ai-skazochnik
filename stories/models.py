from django.db import models


class FairyTale(models.Model):
    title = models.CharField(
        max_length=255,
        verbose_name='Название'
    )

    heroes = models.TextField(
        verbose_name='Герои'
    )

    age_group = models.CharField(
        max_length=50,
        verbose_name='Возраст'
    )

    moral = models.CharField(
        max_length=255,
        verbose_name='Мораль'
    )

    story_text = models.TextField(
        verbose_name='Текст сказки'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )
    audio_file = models.FileField(
        upload_to='audio/',
        blank=True,
        null=True,
        verbose_name='Озвучка'
    )

    voice_tone = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Тональность озвучки'
    )
    video_file = models.FileField(
        upload_to='videos/',
        blank=True,
        null=True,
        verbose_name='Видео'
    )
    video_file = models.FileField(
        upload_to='cartoons/',
        blank=True,
        null=True,
        verbose_name='Готовый мультфильм'
    )
    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'Сказка'
        verbose_name_plural = 'Сказки'
        ordering = ['-created_at']
class FairyTaleScene(models.Model):
    fairy_tale = models.ForeignKey(
        FairyTale,
        on_delete=models.CASCADE,
        related_name='scenes',
        verbose_name='Сказка'
    )

    number = models.PositiveIntegerField(
        verbose_name='Номер сцены'
    )

    title = models.CharField(
        max_length=255,
        verbose_name='Название сцены'
    )

    description = models.TextField(
        verbose_name='Описание'
    )

    dialogue = models.TextField(
        blank=True,
        verbose_name='Диалог'
    )

    video_prompt = models.TextField(
        verbose_name='Промпт для видео'
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )
    image_file = models.ImageField(
        upload_to='scene_images/',
        blank=True,
        null=True,
        verbose_name='Иллюстрация'
    )
    scene_video_file = models.FileField(
        upload_to='scene_videos/',
        blank=True,
        null=True,
        verbose_name='Видео сцены'
    )
    scene_audio_file = models.FileField(
        upload_to='scene_audio/',
        blank=True,
        null=True,
        verbose_name='Озвучка сцены'
    )
    scene_final_video = models.FileField(
        upload_to='scene_final_videos/',
        blank=True,
        null=True,
        verbose_name='Видео со звуком'
    )
    models_lab_request_id = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='ModelsLab request ID'
    )
    def __str__(self):
        return f'{self.fairy_tale.title} — сцена {self.number}'

    class Meta:
        verbose_name = 'Сцена сказки'
        verbose_name_plural = 'Сцены сказок'
        ordering = ['number']        
        