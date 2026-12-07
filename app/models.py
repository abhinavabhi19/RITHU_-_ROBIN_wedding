import os
from django.db import models

class WeddingSetting(models.Model):
    title = models.CharField(max_length=200, default="Robin Roy & Rithu Mariya Babu Wedding")
    wedding_date = models.CharField(max_length=100, default="Saturday, 16 January 2027")
    wedding_time = models.CharField(max_length=100, default="10:00 AM")
    auditorium_time = models.CharField(max_length=100, default="1:00 PM")
    target_iso_datetime = models.CharField(max_length=100, default="2027-01-16T10:00:00+05:30")
    venue_name = models.CharField(max_length=255, default="St. Ignatius Parish Hall, Kanjiramattom")
    venue_details = models.CharField(max_length=255, default="St. George Jacobite Syrian Cathedral, Karingachira")
    
    # Bride Details & Image
    bride_name = models.CharField(max_length=100, default="Rithu Mariya Babu")
    bride_parents = models.CharField(max_length=255, default="D/o. Babu Tharian & Sheeba Babu")
    bride_house = models.CharField(max_length=255, default="Parackal House, Angamaly")
    bride_image = models.ImageField(upload_to='wedding/profiles/', blank=True, null=True, help_text="Upload Bride Photo for the Bride Card")

    # Groom Details & Image
    groom_name = models.CharField(max_length=100, default="Robin Roy")
    groom_parents = models.CharField(max_length=255, default="S/o. (Late) Roy Thomas & Bindhu Roy")
    groom_house = models.CharField(max_length=255, default="Thottukadavil House, Kanjiramattom")
    groom_image = models.ImageField(upload_to='wedding/profiles/', blank=True, null=True, help_text="Upload Groom Photo for the Groom Card")

    # Banner / Card
    banner_card_image = models.ImageField(upload_to='wedding/banner/', blank=True, null=True, help_text="Upload Wedding Invitation Card Image")
    wedding_song = models.FileField(
        upload_to='wedding/audio/',
        blank=True,
        null=True,
        help_text="Upload an MP3 file to use as the website's wedding song.",
    )

    class Meta:
        verbose_name = "Wedding Settings & Profile"
        verbose_name_plural = "Wedding Settings & Profiles"

    def __str__(self):
        return f"{self.groom_name} & {self.bride_name} ({self.wedding_date})"


class GuestPhoto(models.Model):
    image = models.ImageField(upload_to='guest_photos/%Y/%m/%d/')
    guest_name = models.CharField(max_length=150, blank=True, default='Guest')
    wishes = models.TextField(blank=True, default='')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    is_approved = models.BooleanField(default=True)

    class Meta:
        ordering = ['-uploaded_at']
        verbose_name = 'Guest Photo'
        verbose_name_plural = 'Guest Photos'

    def __str__(self):
        return f"{self.guest_name} - {self.uploaded_at.strftime('%d %b %Y %H:%M')}"

    @property
    def filename(self):
        return os.path.basename(self.image.name) if self.image else ''
