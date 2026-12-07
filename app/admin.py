import io
import os
import zipfile

from django.contrib import admin
from django.http import HttpResponse
from django.utils.html import format_html
from .models import GuestPhoto, WeddingSetting

@admin.register(WeddingSetting)
class WeddingSettingAdmin(admin.ModelAdmin):
    list_display = ('title', 'bride_preview', 'groom_preview', 'wedding_date', 'venue_name')
    fieldsets = (
        ("General Wedding Info", {
            "fields": ("title", "wedding_date", "wedding_time", "auditorium_time", "target_iso_datetime", "venue_name", "venue_details")
        }),
        ("Website Banner & Music", {
            "fields": ("banner_card_image", "banner_preview", "wedding_song")
        }),
        ("Bride Profile & Photo", {
            "fields": ("bride_name", "bride_parents", "bride_house", "bride_image", "bride_large_preview")
        }),
        ("Groom Profile & Photo", {
            "fields": ("groom_name", "groom_parents", "groom_house", "groom_image", "groom_large_preview")
        }),
    )
    readonly_fields = ('banner_preview', 'bride_large_preview', 'groom_large_preview')

    def bride_preview(self, obj):
        if obj.bride_image:
            return format_html('<img src="{}" style="height: 50px; width: 50px; object-fit: cover; border-radius: 8px; border: 2px solid #D4AF37; box-shadow: 0 2px 6px rgba(0,0,0,0.2);" />', obj.bride_image.url)
        return "No Photo"
    bride_preview.short_description = "Bride Photo"

    def groom_preview(self, obj):
        if obj.groom_image:
            return format_html('<img src="{}" style="height: 50px; width: 50px; object-fit: cover; border-radius: 8px; border: 2px solid #D4AF37; box-shadow: 0 2px 6px rgba(0,0,0,0.2);" />', obj.groom_image.url)
        return "No Photo"
    groom_preview.short_description = "Groom Photo"

    def banner_preview(self, obj):
        if obj.banner_card_image:
            return format_html('<img src="{}" style="max-height: 200px; border-radius: 10px; border: 2px solid #D4AF37;" />', obj.banner_card_image.url)
        return format_html(
            '<img src="/static/images/wedding_invitation_banner.jpg" '
            'alt="Wedding invitation banner preview" '
            'style="max-height: 200px; border-radius: 10px; border: 2px solid #D4AF37;" />'
        )
    banner_preview.short_description = "Current Banner Preview"

    def bride_large_preview(self, obj):
        if obj.bride_image:
            return format_html('<img src="{}" style="max-height: 220px; border-radius: 10px; border: 2px solid #D4AF37;" />', obj.bride_image.url)
        return "No Photo"
    bride_large_preview.short_description = "Current Bride Photo"

    def groom_large_preview(self, obj):
        if obj.groom_image:
            return format_html('<img src="{}" style="max-height: 220px; border-radius: 10px; border: 2px solid #D4AF37;" />', obj.groom_image.url)
        return "No Photo"
    groom_large_preview.short_description = "Current Groom Photo"


@admin.register(GuestPhoto)
class GuestPhotoAdmin(admin.ModelAdmin):
    list_display = ('id', 'photo_thumbnail', 'guest_name', 'uploaded_at', 'full_view_link', 'is_approved')
    list_filter = ('is_approved', 'uploaded_at')
    search_fields = ('guest_name',)
    date_hierarchy = 'uploaded_at'
    list_per_page = 50
    readonly_fields = ('uploaded_at', 'photo_large_display', 'full_view_link')
    fields = ('image', 'photo_large_display', 'guest_name', 'is_approved', 'uploaded_at', 'full_view_link')
    actions = ['approve_photos', 'unapprove_photos', 'download_selected_photos']

    def photo_thumbnail(self, obj):
        if obj.image:
            return format_html(
                '<a href="{}" target="_blank" title="Click to view full photo">'
                '<img src="{}" style="height: 75px; width: 75px; object-fit: cover; border-radius: 10px; border: 2px solid #D4AF37; box-shadow: 0 4px 10px rgba(0,0,0,0.25); transition: transform 0.2s;" onmouseover="this.style.transform=\'scale(1.15)\'" onmouseout="this.style.transform=\'scale(1)\'" />'
                '</a>',
                obj.image.url, obj.image.url
            )
        return "No Image"
    photo_thumbnail.short_description = "Photo Preview"

    def full_view_link(self, obj):
        if obj.image:
            return format_html(
                '<a href="{}" target="_blank" style="padding: 6px 12px; background: #7B081F; color: #F5D77F; border-radius: 6px; font-weight: bold; text-decoration: none; border: 1px solid #D4AF37;">'
                'View Full Image &rarr;</a>',
                obj.image.url
            )
        return "-"
    full_view_link.short_description = "Open Full Image"

    def photo_large_display(self, obj):
        if obj.image:
            return format_html(
                '<a href="{}" target="_blank">'
                '<img src="{}" style="max-height: 320px; max-width: 100%; border-radius: 12px; border: 3px solid #D4AF37; box-shadow: 0 6px 20px rgba(0,0,0,0.3);" />'
                '</a>',
                obj.image.url, obj.image.url
            )
        return "No Image"
    photo_large_display.short_description = "Full Resolution Preview"

    def approve_photos(self, request, queryset):
        queryset.update(is_approved=True)
    approve_photos.short_description = "Approve selected photos"

    def unapprove_photos(self, request, queryset):
        queryset.update(is_approved=False)
    unapprove_photos.short_description = "Unapprove selected photos"

    @admin.action(description="Download selected photos as ZIP")
    def download_selected_photos(self, request, queryset):
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            for idx, photo in enumerate(queryset.order_by('pk'), 1):
                extension = os.path.splitext(photo.image.name)[1]
                safe_guest = "".join(
                    char for char in photo.guest_name
                    if char.isalnum() or char in (' ', '_', '-')
                ).strip() or 'Guest'
                filename = f"{idx:03d}_{safe_guest}_{photo.id}{extension}"
                with photo.image.open('rb') as image_file:
                    zip_file.writestr(filename, image_file.read())

        response = HttpResponse(zip_buffer.getvalue(), content_type='application/zip')
        response['Content-Disposition'] = 'attachment; filename="Robin_Roy_Rithu_Mariya_Babu_Wedding_Guest_Photos.zip"'
        return response
