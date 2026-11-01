from django.db import migrations, models
import django.db.models.deletion
from django.conf import settings
class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name='Game', fields=[
            ('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),
            ('title',models.CharField(max_length=120,verbose_name='遊戲名稱')),
            ('en_title',models.CharField(blank=True,max_length=120,verbose_name='英文名稱')),
            ('category',models.CharField(max_length=60,verbose_name='分類')),
            ('rating_level',models.PositiveSmallIntegerField(default=0,verbose_name='年齡下限')),
            ('rating_label',models.CharField(max_length=60,verbose_name='分級標籤')),
            ('rating_desc',models.TextField(blank=True,verbose_name='分級說明')),
            ('score',models.DecimalField(decimal_places=1,default=0,max_digits=3,verbose_name='展示評分')),
            ('players',models.CharField(max_length=120,verbose_name='遊玩模式')),
            ('tags',models.CharField(blank=True,max_length=255,verbose_name='標籤')),
            ('description',models.TextField(verbose_name='內容介紹')),
            ('controls_type',models.CharField(default='SINGLE_WASD',max_length=40,verbose_name='控制方式')),
            ('cover_gradient',models.CharField(default='linear-gradient(135deg,#38bdf8,#1d4ed8)',max_length=200,verbose_name='封面漸層')),
            ('game_file',models.CharField(blank=True,max_length=100,verbose_name='遊戲 HTML 檔案名稱')),
        ]),
        migrations.CreateModel(name='Profile', fields=[
            ('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),
            ('birthdate',models.DateField(verbose_name='出生日期')),
            ('user',models.OneToOneField(on_delete=django.db.models.deletion.CASCADE,related_name='profile',to=settings.AUTH_USER_MODEL)),
        ]),
    ]
