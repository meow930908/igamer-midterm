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

from .models import UIEvent, Feedback

class ReadOnlyAdmin(admin.ModelAdmin):
    def get_readonly_fields(self, request, obj=None):
        return [f.name for f in self.model._meta.fields]
    def has_add_permission(self, request): return False
    def has_change_permission(self, request, obj=None): return False
    def has_delete_permission(self, request, obj=None): return False

@admin.register(UIEvent)
class UIEventAdmin(ReadOnlyAdmin):
    list_display = ('event_type','page_id','target_id','occurred_at','session_id','test_phase')
    list_filter = ('event_type','page_id','occurred_at','test_phase')
    search_fields = ('event_id','session_id','target_id')
    ordering = ('-occurred_at',)

@admin.register(Feedback)
class FeedbackAdmin(ReadOnlyAdmin):
    list_display = ('id','page_id','rating','comment','created_at')
    list_filter = ('page_id','rating','created_at')
    search_fields = ('page_id','comment')
    ordering = ('-created_at',)
