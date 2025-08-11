from django.urls import path
from . import views

urlpatterns = [
    path('', views.game_view, name='game_view'),
    path('make_move/', views.make_move, name='make_move'),
    path('remove_piece/', views.remove_piece, name='remove_piece'),
    path('reset/', views.reset_game, name='reset_game'),
]
