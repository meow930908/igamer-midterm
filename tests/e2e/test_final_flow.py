import pytest


@pytest.mark.e2e
def test_search_registration_detail(e2e_page, live_server, seeded_games):
    page = e2e_page
    page.goto(live_server.url)
    page.locator('#searchInput').fill('不存在遊戲xyz')
    page.locator('.empty-state button').click()
    assert page.locator('.game-card').count() == 14
    page.locator('button', has_text='會員註冊').first.click()
    page.locator('#authPassword').fill('abcd')
    assert '還需要 4 碼' in page.locator('#passwordHint').inner_text()
    assert page.locator('#authBirthdate').evaluate('e=>e.required')
    page.locator('#tabLogin').click()
    assert page.locator('#authEmail').is_disabled()
    page.keyboard.press('Escape')
    page.locator('#trackingToggle').click()
    assert not page.evaluate('UITracker.isEnabled()')
    page.goto(live_server.url + '/games/5/')
    assert not page.evaluate('UITracker.isEnabled()')
    assert page.locator('#detailView .filter-tools a').count() == 3
