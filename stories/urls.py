from django.urls import path
from .views import home, tale_list, tale_detail, generate_tale_audio, generate_scene_image, create_tale_video, generate_tale_video, generate_scene_video, check_scene_video, generate_scene_audio, merge_scene_video

urlpatterns = [
    path('', home, name='home'),
    path('tales/', tale_list, name='tale_list'),
    path('tales/<int:tale_id>/', tale_detail, name='tale_detail'),
    path('tales/<int:tale_id>/generate-audio/', generate_tale_audio, name='generate_tale_audio'),
    path('scenes/<int:scene_id>/generate-image/', generate_scene_image, name='generate_scene_image'),
    path('tales/<int:tale_id>/generate-video/', generate_tale_video, name='generate_tale_video'),
    path('scenes/<int:scene_id>/generate-video/', generate_scene_video, name='generate_scene_video'),
    path('scenes/<int:scene_id>/check-video/', check_scene_video, name='check_scene_video'),
    path('scenes/<int:scene_id>/generate-audio/', generate_scene_audio, name='generate_scene_audio'),
    path('scenes/<int:scene_id>/merge-video/', merge_scene_video, name='merge_scene_video'),
    path('tales/<int:tale_id>/generate-video/', generate_tale_video, name='generate_tale_video'),
]