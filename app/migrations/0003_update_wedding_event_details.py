from django.db import migrations, models


def update_wedding_settings(apps, schema_editor):
    WeddingSetting = apps.get_model('app', 'WeddingSetting')
    WeddingSetting.objects.all().update(
        wedding_time='10:00 AM',
        auditorium_time='1:00 PM',
        target_iso_datetime='2027-01-16T10:00:00+05:30',
        venue_name='St. Ignatius Parish Hall, Kanjiramattom',
        venue_details='St. George Jacobite Syrian Cathedral, Karingachira',
    )


def restore_wedding_settings(apps, schema_editor):
    WeddingSetting = apps.get_model('app', 'WeddingSetting')
    WeddingSetting.objects.all().update(
        wedding_time='11:00 AM Onwards',
        target_iso_datetime='2027-01-16T11:00:00+05:30',
        venue_name='Carnation Convention Centre',
        venue_details='St. Marys Jacobite Church, Angamaly',
    )


class Migration(migrations.Migration):

    dependencies = [
        ('app', '0002_weddingsetting'),
    ]

    operations = [
        migrations.AddField(
            model_name='weddingsetting',
            name='auditorium_time',
            field=models.CharField(default='1:00 PM', max_length=100),
        ),
        migrations.AlterField(
            model_name='weddingsetting',
            name='wedding_time',
            field=models.CharField(default='10:00 AM', max_length=100),
        ),
        migrations.AlterField(
            model_name='weddingsetting',
            name='target_iso_datetime',
            field=models.CharField(default='2027-01-16T10:00:00+05:30', max_length=100),
        ),
        migrations.AlterField(
            model_name='weddingsetting',
            name='venue_name',
            field=models.CharField(default='St. Ignatius Parish Hall, Kanjiramattom', max_length=255),
        ),
        migrations.AlterField(
            model_name='weddingsetting',
            name='venue_details',
            field=models.CharField(default='St. George Jacobite Syrian Cathedral, Karingachira', max_length=255),
        ),
        migrations.RunPython(update_wedding_settings, restore_wedding_settings),
    ]
