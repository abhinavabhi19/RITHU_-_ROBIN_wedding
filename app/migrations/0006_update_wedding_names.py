from django.db import migrations, models


def update_wedding_names(apps, schema_editor):
    WeddingSetting = apps.get_model('app', 'WeddingSetting')
    WeddingSetting.objects.all().update(
        title='Robin Roy & Rithu Mariya Babu Wedding',
        groom_name='Robin Roy',
        bride_name='Rithu Mariya Babu',
    )


def restore_wedding_names(apps, schema_editor):
    WeddingSetting = apps.get_model('app', 'WeddingSetting')
    WeddingSetting.objects.all().update(
        title='Rithu & Robin Wedding',
        groom_name='Robin',
        bride_name='Rithu',
    )


class Migration(migrations.Migration):
    dependencies = [
        ('app', '0005_weddingsetting_wedding_song'),
    ]

    operations = [
        migrations.AlterField(
            model_name='weddingsetting',
            name='title',
            field=models.CharField(default='Robin Roy & Rithu Mariya Babu Wedding', max_length=200),
        ),
        migrations.AlterField(
            model_name='weddingsetting',
            name='bride_name',
            field=models.CharField(default='Rithu Mariya Babu', max_length=100),
        ),
        migrations.AlterField(
            model_name='weddingsetting',
            name='groom_name',
            field=models.CharField(default='Robin Roy', max_length=100),
        ),
        migrations.RunPython(update_wedding_names, restore_wedding_names),
    ]
