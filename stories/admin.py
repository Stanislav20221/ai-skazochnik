from django.contrib import admin
from .models import FairyTale, FairyTaleScene


class FairyTaleSceneInline(admin.TabularInline):
    model = FairyTaleScene
    extra = 0


@admin.register(FairyTale)
class FairyTaleAdmin(admin.ModelAdmin):
    list_display = ('title', 'age_group', 'moral', 'created_at')
    search_fields = ('title', 'heroes', 'story_text')
    list_filter = ('age_group', 'moral', 'created_at')
    inlines = [FairyTaleSceneInline]


@admin.register(FairyTaleScene)
class FairyTaleSceneAdmin(admin.ModelAdmin):
    list_display = ('fairy_tale', 'number', 'title', 'image_file', 'created_at')
    search_fields = ('title', 'description', 'dialogue', 'video_prompt')
    list_filter = ('created_at',)