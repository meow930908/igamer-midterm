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
        self.assertEqual(response.context['games_data'][0]['title'], '測試遊戲')
        self.assertContains(response, 'games-data')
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

from django.test import Client
from django.utils import timezone
from .models import UIEvent, Feedback

class AnalyticsTests(TestCase):
    def payload(self, **kwargs):
        return {**dict(event_id='event-1',session_id='session-1',seq=1,event_type='page_view',page_id='home',occurred_at=timezone.now().isoformat(),ui_version='v2',test_phase='peer_test',data={}), **kwargs}
    def post(self, url, data, client=None, **headers):
        return (client or self.client).post(url,data,content_type='application/json',**headers)
    def test_event_and_retry(self):
        payload=self.payload(data={'keyword_length':4,'password':'must-not-store'})
        r=self.post('/api/events/',payload); self.assertEqual(r.status_code,200)
        r2=self.post('/api/events/',payload); self.assertEqual(r.json()['id'],r2.json()['id']); self.assertTrue(r2.json()['duplicate'])
        self.assertEqual(UIEvent.objects.count(),1); self.assertEqual(UIEvent.objects.get().data,{'keyword_length':4})
        self.assertEqual(self.post('/api/events/',{**payload,'seq':2}).status_code,409)
    def test_invalid_event(self):
        for data in [{},self.payload(seq=True),self.payload(occurred_at='2026-01-01T00:00:00'),self.payload(event_type='page_duration',data={'visible_ms':-1}),self.payload(page_id='unknown')]:
            self.assertEqual(self.post('/api/events/',data).status_code,400)
        self.assertEqual(UIEvent.objects.count(),0)
    def test_feedback(self):
        r=self.post('/api/feedback/',{'page_id':'home','rating':'like','comment':'方便使用'}); self.assertEqual(r.status_code,200)
        self.assertEqual(Feedback.objects.get(pk=r.json()['id']).comment,'方便使用')
        self.assertEqual(self.post('/api/feedback/',{'page_id':'home','rating':'like','comment':'  '}).status_code,400)
    def test_csrf(self):
        c=Client(enforce_csrf_checks=True)
        self.assertEqual(self.post('/api/events/',self.payload(),c).status_code,403)
        c.get('/'); token=c.cookies['csrftoken'].value
        self.assertEqual(self.post('/api/events/',self.payload(),c,HTTP_X_CSRFTOKEN=token).status_code,200)
    def test_dashboard(self):
        self.assertEqual(self.client.get('/admin/dashboard/').status_code,302)
        user=User.objects.create_user('staff',password='a-long-test-password',is_staff=True,is_superuser=True)
        self.client.force_login(user)
        self.post('/api/events/',self.payload(event_type='page_duration',data={'visible_ms':15000}))
        self.post('/api/feedback/',{'page_id':'home','rating':'like','comment':'測試'})
        response=self.client.get('/admin/dashboard/'); self.assertEqual(response.status_code,200)
        self.assertEqual(response.context['total'],1); self.assertEqual(response.context['chart_data']['duration']['values'],[15.0]); self.assertEqual(response.context['likes'],1)
        self.assertContains(self.client.get('/admin/'),'開啟使用者行為統計 Dashboard')
        self.assertEqual(self.client.get('/admin/games/uievent/add/').status_code,403)
        self.assertEqual(self.client.get('/admin/games/uievent/').status_code,200)
    def test_empty_dashboard(self):
        self.client.force_login(User.objects.create_superuser('admin2',password='test-password'))
        r=self.client.get('/admin/dashboard/'); self.assertEqual(r.status_code,200); self.assertEqual(r.context['total'],0)
