import pytest
from playwright.sync_api import expect

from games.models import Game


@pytest.mark.e2e
def test_icefire_in_sandbox(e2e_page, live_server, seeded_games, adult_member, login_as):
    game = Game.objects.get(game_file='ice_and_fire.html')
    assert game.rating_level == 6
    login_as(e2e_page.context, adult_member, live_server)
    e2e_page.goto(f'{live_server.url}/games/{game.pk}/play/')
    frame = e2e_page.frame_locator('#gameIframe')
    expect(frame.locator('#lvlPick button')).to_have_count(8)
    frame.locator('#startBtn').click(timeout=5000)
    expect(frame.locator('#hud')).to_be_visible()
    e2e_page.keyboard.press('Tab')
    expect(frame.locator('#stats')).to_contain_text('單人模式')
    e2e_page.keyboard.press('Escape')
    frame.locator('#quitBtn').click(timeout=3000)
    frame.locator('#lvlPick button').last.click(timeout=3000)
    expect(frame.locator('#lvlName')).to_contain_text('第 8 關')
    expect(frame.locator('#stats')).to_contain_text('雙人模式')
