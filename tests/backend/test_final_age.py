from datetime import date
from unittest.mock import patch

from django.contrib.auth.models import User
import pytest

from games.models import Profile
from tests.factories import make_game


@pytest.mark.django_db
@pytest.mark.parametrize('birthday,status', [
    (None, 403), (date(2026, 12, 25), 403), (date(2020, 12, 26), 403), (date(2020, 12, 25), 200),
])
def test_protected_six(client, birthday, status):
    game = make_game(rating_level=6, rating_label='6+ 保護級')
    if birthday:
        user = User.objects.create_user(username='tester')
        Profile.objects.create(user=user, birthdate=birthday)
        client.force_login(user)
    with patch('games.models.timezone.localdate', return_value=date(2026, 12, 25)):
        for url in [f'/api/games/{game.pk}/access/', f'/games/{game.pk}/play/', f'/games/{game.pk}/frame/']:
            response = client.get(url)
            assert response.status_code == status
            if url.endswith('/access/'):
                assert response.json()['allowed'] == (status == 200)
