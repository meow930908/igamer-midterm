from django.contrib import admin
from django.contrib.auth.models import User
from .models import Game, Profile

@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    list_display = ('title','category','score','rating_label','game_file')
    search_fields = ('title','en_title','tags','category')
    list_filter = ('category','rating_level')

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user','birthdate')
    search_fields = ('user__username',)
