from django.db import migrations


def clear_old_invitation_banner(apps, schema_editor):
    WeddingSetting = apps.get_model('app', 'WeddingSetting')
    WeddingSetting.objects.filter(
        banner_card_image='wedding/banner/wedding_invitation_card.jpg',
    ).update(banner_card_image='')


class Migration(migrations.Migration):

    dependencies = [
        ('app', '0003_update_wedding_event_details'),
    ]

    operations = [
        migrations.RunPython(clear_old_invitation_banner, migrations.RunPython.noop),
    ]
