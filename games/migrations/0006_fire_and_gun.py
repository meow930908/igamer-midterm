from django.db import migrations

TITLE = '火力全開：特種交鋒'
OLD = {'game_file': '', 'players': '單人 / 線上對戰', 'tags': '3D射擊,特種部隊,生存競技', 'description': '高擬真第一人稱戰術射擊遊戲，深入敵後執行高風險特種作戰任務，考驗極限槍法與戰術掩護。', 'rating_desc': '警告：本遊戲包含擬真槍戰、暴力與血腥特效，未滿 18 歲之未成年人禁止遊玩。'}
NEW = {'game_file': 'fire_and_gun.html', 'players': '單人挑戰', 'tags': '射擊,俯視角,生存,波次防守,裝備升級', 'description': '守住街道，擊退一波波敵人。每波結束後可用賞金購買武器與護甲，每 5 波挑戰裝甲首領。', 'rating_desc': '本遊戲含槍戰、暴力及爆炸特效，限年滿 18 歲的會員遊玩。'}


def activate(apps, schema_editor):
    games = apps.get_model('games', 'Game').objects.using(schema_editor.connection.alias)
    for game in games.filter(title=TITLE, rating_level=18, game_file=''):
        changes = {key: value for key, value in NEW.items() if getattr(game, key) == OLD[key]}
        games.filter(pk=game.pk, game_file='').update(**changes)


def revert(apps, schema_editor):
    games = apps.get_model('games', 'Game').objects.using(schema_editor.connection.alias)
    for game in games.filter(title=TITLE, rating_level=18, game_file=NEW['game_file']):
        changes = {key: value for key, value in OLD.items() if getattr(game, key) == NEW[key]}
        games.filter(pk=game.pk).update(**changes)


class Migration(migrations.Migration):
    dependencies = [('games', '0005_adminactionproposal_alter_game_options_and_more')]
    operations = [migrations.RunPython(activate, revert)]
