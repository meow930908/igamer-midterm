from django.db import models
from django.contrib.auth.models import User

class Game(models.Model):
    title = models.CharField('遊戲名稱', max_length=120)
    en_title = models.CharField('英文名稱', max_length=120, blank=True)
    category = models.CharField('分類', max_length=60)
    rating_level = models.PositiveSmallIntegerField('年齡下限', default=0)
    rating_label = models.CharField('分級標籤', max_length=60)
    rating_desc = models.TextField('分級說明', blank=True)
    score = models.DecimalField('展示評分', max_digits=3, decimal_places=1, default=0)
    players = models.CharField('遊玩模式', max_length=120)
    tags = models.CharField('標籤', max_length=255, blank=True)
    description = models.TextField('內容介紹')
    controls_type = models.CharField('控制方式', max_length=40, default='SINGLE_WASD')
    cover_gradient = models.CharField('封面漸層', max_length=200, default='linear-gradient(135deg,#38bdf8,#1d4ed8)')
    game_file = models.CharField('遊戲 HTML 檔案名稱', max_length=100, blank=True)
    def __str__(self): return self.title
    def as_dict(self):
        return {
            'id': self.id, 'title': self.title, 'en_title': self.en_title,
            'category': self.category, 'rating_level': self.rating_level,
            'rating_label': self.rating_label, 'rating_desc': self.rating_desc,
            'score': float(self.score), 'players': self.players,
            'tags': self.tags, 'description': self.description,
            'controls_type': self.controls_type, 'cover_gradient': self.cover_gradient,
            'game_url': f'/games/{self.id}/frame/' if self.game_file else '',
        }

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    birthdate = models.DateField('出生日期')
    def __str__(self): return self.user.username


class UIEvent(models.Model):
    event_id = models.CharField(max_length=100, unique=True)
    session_id = models.CharField(max_length=100, db_index=True)
    seq = models.PositiveIntegerField()
    event_type = models.CharField(max_length=100, db_index=True)
    page_id = models.CharField(max_length=100, db_index=True)
    target_id = models.CharField(max_length=100, blank=True)
    occurred_at = models.DateTimeField(db_index=True)
    ui_version = models.CharField(max_length=50, blank=True)
    test_phase = models.CharField(max_length=50, blank=True)
    data = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.event_id


class Feedback(models.Model):
    page_id = models.CharField(max_length=100, db_index=True)
    rating = models.CharField(max_length=10, choices=[('like', '按讚'), ('dislike', '倒讚')])
    comment = models.TextField(max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.page_id}: {self.rating}'
