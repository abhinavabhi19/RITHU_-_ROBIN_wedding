import os
from django.conf import settings
from django.shortcuts import render
from django.http import JsonResponse
from .models import GuestPhoto, WeddingSetting

def index(request):
    """Main wedding landing page."""
    recent_photos = GuestPhoto.objects.filter(is_approved=True).order_by('-uploaded_at')[:12]
    total_photos = GuestPhoto.objects.count()
    wedding = WeddingSetting.objects.first()

    # Load base64 image strings to guarantee 100% visual display across all browsers & environments
    bride_b64 = ''
    groom_b64 = ''
    try:
        bride_txt = os.path.join(settings.BASE_DIR, 'static', 'images', 'bride_b64.txt')
        groom_txt = os.path.join(settings.BASE_DIR, 'static', 'images', 'groom_b64.txt')
        if os.path.exists(bride_txt):
            with open(bride_txt, 'r') as f:
                bride_b64 = f.read().strip()
        if os.path.exists(groom_txt):
            with open(groom_txt, 'r') as f:
                groom_b64 = f.read().strip()
    except Exception:
        pass
    
    context = {
        'recent_photos': recent_photos,
        'total_photos': total_photos,
        'wedding': wedding,
        'bride_b64': bride_b64,
        'groom_b64': groom_b64,
        'event': {
            'bride': wedding.bride_name if wedding else 'Rithu Mariya Babu',
            'bride_parents': wedding.bride_parents if wedding else 'D/o. Babu Tharian & Sheeba Babu',
            'bride_house': wedding.bride_house if wedding else 'Parackal House, Angamaly',
            'groom': wedding.groom_name if wedding else 'Robin Roy',
            'groom_parents': wedding.groom_parents if wedding else 'S/o. (Late) Roy Thomas & Bindhu Roy',
            'groom_house': wedding.groom_house if wedding else 'Thottukadavil House, Kanjiramattom',
            'date': wedding.wedding_date if wedding else 'Saturday, 16 January 2027',
            'time': wedding.wedding_time if wedding else '10:00 AM',
            'auditorium_time': wedding.auditorium_time if wedding else '1:00 PM',
            'iso_datetime': wedding.target_iso_datetime if wedding else '2027-01-16T10:00:00+05:30',
            'venue': wedding.venue_name if wedding else 'St. Ignatius Parish Hall, Kanjiramattom',
            'church': wedding.venue_details if wedding else 'St. George Jacobite Syrian Cathedral, Karingachira',
            'church_maps_url': 'https://maps.google.com/?q=St.+George+Jacobite+Syrian+Cathedral+Karingachira',
            'google_maps_url': 'https://maps.app.goo.gl/JVR5foXWJeEpDkZe8',
        }
    }
    return render(request, 'index.html', context)


def upload_photos(request):
    """API endpoint for multi-photo guest upload."""
    if request.method == 'POST':
        images = request.FILES.getlist('images')
        guest_name = request.POST.get('guest_name', '').strip() or 'Well Wisher'
        
        if not images:
            return JsonResponse({'success': False, 'error': 'Please select at least one image to upload.'}, status=400)
        
        saved_photos = []
        for img in images:
            if not img.content_type.startswith('image/'):
                continue
            photo = GuestPhoto.objects.create(
                image=img,
                guest_name=guest_name,
                is_approved=True
            )
            saved_photos.append({
                'id': photo.id,
                'url': photo.image.url,
                'guest_name': photo.guest_name,
                'uploaded_at': photo.uploaded_at.strftime('%b %d, %Y %I:%M %p')
            })
            
        return JsonResponse({
            'success': True,
            'message': f'Thank you {guest_name}! {len(saved_photos)} photo(s) uploaded successfully.',
            'count': len(saved_photos),
            'photos': saved_photos
        })
        
    return JsonResponse({'success': False, 'error': 'Invalid request method.'}, status=405)


