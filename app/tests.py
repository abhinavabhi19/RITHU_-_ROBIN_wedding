import io
import zipfile
from PIL import Image
from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from .models import GuestPhoto, WeddingSetting

class WeddingAppTests(TestCase):
    def setUp(self):
        self.client = Client()

    def create_test_image(self, name='test.jpg'):
        file_obj = io.BytesIO()
        image = Image.new('RGB', (100, 100), color=(212, 175, 55))
        image.save(file_obj, 'JPEG')
        file_obj.seek(0)
        return SimpleUploadedFile(name, file_obj.read(), content_type='image/jpeg')

    def test_homepage_renders(self):
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode('utf-8')
        self.assertIn('Robin Roy & Rithu Mariya Babu', content)
        self.assertNotIn('wei-inner-card', content)
        self.assertNotIn('{{ wedding.', content)
        self.assertIn('TAP TO OPEN', content)
        self.assertIn('St. George Jacobite Syrian Cathedral, Karingachira', content)
        self.assertIn('St. Ignatius Parish Hall, Kanjiramattom', content)
        self.assertIn('https://maps.app.goo.gl/JVR5foXWJeEpDkZe8', content)
        self.assertIn('10:00 AM IST', content)
        self.assertIn('1:00 PM', content)
        self.assertNotIn('Engagement', content)
        self.assertNotIn('Carnation Convention Centre', content)
        self.assertNotIn('wedding_card.jpg', content)
        self.assertIn('16 January 2027', content)
        self.assertIn('bride_card.jpg', content)
        self.assertIn('groom_card.jpg', content)
        self.assertIn('Rithu Mariya Babu', content)
        self.assertIn('Robin Roy', content)
        self.assertNotIn('{{ event.bride', content)
        self.assertNotIn('{{ event.groom', content)
        self.assertNotIn('Heartfelt Wishes / Message', content)
        self.assertNotIn('guest-wishes-input', content)
        self.assertIn('/static/images/wedding_invitation_banner.jpg', content)
        self.assertIn('h-[80vh]', content)
        self.assertIn('max-h-[80vh]', content)
        self.assertIn('max-h-[82vh]', content)
        self.assertIn('/static/audio/romantic_wedding_song.mp3', content)

    def test_wedding_song_can_be_uploaded_in_admin_and_used(self):
        wedding = WeddingSetting.objects.create(
            wedding_song=SimpleUploadedFile(
                'custom_song.mp3',
                b'audio content',
                content_type='audio/mpeg',
            ),
        )
        try:
            response = self.client.get(reverse('index'))
            self.assertContains(response, wedding.wedding_song.url)

            admin_user = get_user_model().objects.create_superuser(
                username='settings-admin',
                email='settings@example.com',
                password='test-password',
            )
            self.client.force_login(admin_user)
            admin_response = self.client.get(
                reverse('admin:app_weddingsetting_change', args=[wedding.pk]),
            )
            self.assertContains(admin_response, 'name="wedding_song"')
            self.assertContains(admin_response, 'wedding_invitation_banner.jpg')
        finally:
            wedding.wedding_song.delete(save=False)

    def test_multi_photo_upload(self):
        img1 = self.create_test_image('snap1.jpg')
        img2 = self.create_test_image('snap2.jpg')

        response = self.client.post(reverse('upload_photos'), {
            'guest_name': 'George & Family',
            'images': [img1, img2]
        })
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertEqual(data['count'], 2)
        self.assertEqual(GuestPhoto.objects.count(), 2)
        self.assertEqual(GuestPhoto.objects.first().guest_name, 'George & Family')
        self.assertEqual(GuestPhoto.objects.first().wishes, '')
        self.assertNotIn('wishes', data['photos'][0])

    def test_guest_photo_management_uses_django_admin(self):
        admin_url = reverse('admin:app_guestphoto_changelist')
        response = self.client.get(admin_url)
        self.assertEqual(response.status_code, 302)
        self.assertIn('/admin/login/', response.url)

        img = self.create_test_image('wedding_snap.jpg')
        GuestPhoto.objects.create(image=img, guest_name='Uncle Jacob')
        admin_user = get_user_model().objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='test-password',
        )
        self.client.force_login(admin_user)

        response = self.client.get(admin_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Uncle Jacob')
        self.assertContains(response, 'Photo Preview')

    def test_admin_can_download_selected_photos(self):
        img = self.create_test_image('wedding_snap.jpg')
        photo = GuestPhoto.objects.create(image=img, guest_name='Uncle Jacob')
        admin_user = get_user_model().objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='test-password',
        )
        self.client.force_login(admin_user)

        response = self.client.post(reverse('admin:app_guestphoto_changelist'), {
            'action': 'download_selected_photos',
            '_selected_action': [str(photo.pk)],
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/zip')
        with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
            self.assertEqual(len(archive.namelist()), 1)
            self.assertIn('Uncle Jacob', archive.namelist()[0])
