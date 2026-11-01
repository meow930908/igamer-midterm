from django.test import TestCase
from django.contrib.auth.models import User
from datetime import date
from .models import Game, Profile

class SiteTests(TestCase):
    def setUp(self):
        self.game = Game.objects.create(title='測試遊戲',en_title='Test',category='休閒趣味',
            rating_level=18,rating_label='18+',players='單人', description='test',game_file='')
    def test_home(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code,200)
        self.assertContains(response, '測試遊戲')
    def test_database_api(self):
        response = self.client.get('/api/games/?q=測試&category=休閒趣味')
        self.assertEqual(response.json()['games'][0]['title'], '測試遊戲')
    def test_blocked_guest(self):
        self.assertEqual(self.client.get(f'/games/{self.game.pk}/play/').status_code,403)
        self.assertEqual(self.client.get(f'/api/games/{self.game.pk}/access/').status_code,403)
    def test_register_login(self):
        r = self.client.post('/api/auth/register/',data='{"username":"testuser","email":"test@example.com","password":"S3curePass!!","birthdate":"2000-01-01"}',content_type='application/json')
        self.assertEqual(r.status_code,200)
        self.assertEqual(self.client.get(f'/games/{self.game.pk}/play/').status_code,200)
        self.client.post('/api/auth/logout/',data='{}',content_type='application/json')
        r = self.client.post('/api/auth/login/',data='{"username":"testuser","password":"wrong"}',content_type='application/json')
        self.assertEqual(r.status_code,400)
