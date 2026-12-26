import pytest
from playwright.sync_api import expect

from games.models import Game


@pytest.mark.e2e
def test_fire_in_sandbox(e2e_page, live_server, seeded_games, adult_member, login_as):
    game = Game.objects.get(game_file='fire_and_gun.html')
    assert game.rating_level == 18
    login_as(e2e_page.context, adult_member, live_server)
    e2e_page.goto(f'{live_server.url}/games/{game.pk}/play/')
    frame = e2e_page.frame_locator('#gameIframe')
    frame.locator('#startBtn').click(timeout=5000)
    expect(frame.locator('#hud')).to_be_visible()
    frame.locator('#pauseBtn').click(timeout=5000)
    expect(frame.locator('#pause')).to_be_visible()
    frame.locator('#resumeBtn').click(timeout=5000)
    expect(frame.locator('#pause')).to_be_hidden()
