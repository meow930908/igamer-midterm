from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('games', '0001_initial')]
    operations = [
        migrations.CreateModel(name='UIEvent', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('event_id', models.CharField(max_length=100, unique=True)),
            ('session_id', models.CharField(db_index=True, max_length=100)),
            ('seq', models.PositiveIntegerField()),
            ('event_type', models.CharField(db_index=True, max_length=100)),
            ('page_id', models.CharField(db_index=True, max_length=100)),
            ('target_id', models.CharField(blank=True, max_length=100)),
            ('occurred_at', models.DateTimeField(db_index=True)),
            ('ui_version', models.CharField(blank=True, max_length=50)),
            ('test_phase', models.CharField(blank=True, max_length=50)),
            ('data', models.JSONField(blank=True, default=dict)),
            ('created_at', models.DateTimeField(auto_now_add=True)),
        ]),
        migrations.CreateModel(name='Feedback', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('page_id', models.CharField(db_index=True, max_length=100)),
            ('rating', models.CharField(choices=[('like', '按讚'), ('dislike', '倒讚')], max_length=10)),
            ('comment', models.TextField(max_length=2000)),
            ('created_at', models.DateTimeField(auto_now_add=True)),
        ]),
    ]
