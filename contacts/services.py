import requests
import time
import logging
from .models import Contact


from celery import shared_task


logger = logging.getLogger(__name__)


@shared_task()
def fetch_coords_background(contact_id):
    from .models import GeoCache  # Local import to avoid circular imports
    
    contact = Contact.objects.get(pk=contact_id)
    city_name = contact.city
    if not GeoCache.objects.filter(city_name=contact.city).exists():
        try:
            headers = {'User-Agent': 'MyWeatherApp/1.0'}
            url = f"https://nominatim.openstreetmap.org/search?q={city_name}&format=json&limit=1"
            
            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                data = response.json()
                if data:
                    GeoCache.objects.update_or_create(
                        city_name=city_name,
                        lat=float(data[0]['lat']),
                        lon=float(data[0]['lon'])
                    )
        except Exception:
            logger.exception('Background error')
        finally:
            # 1. Wait 1.1 seconds for Nominatim's limit
            time.sleep(1.1)


def fetch_weather_by_coords(lats, lons):
    headers = {'User-Agent': 'MyGeocodingApp/1.0'}
                
    weather_api_key = f'https://api.open-meteo.com/v1/forecast?latitude={lats}&longitude={lons}&current_weather=true'

    try:
        response_weather = requests.get(weather_api_key, headers=headers)
        data = response_weather.json()
    except (requests.RequestException, ValueError): # Catch timeout, connection error, http error. ValueError: API -> http, empty response body, jsonDecodeError - invalid json
        data = []

    if isinstance(data, dict):
        data = [data]

    weather = []

    for item in data:
        units = item['current_weather_units']
        values = item['current_weather']
        weather.append({'temp': f'{values['temperature']} {units['temperature']}', 'wind': f'{values['windspeed']} {units['windspeed']}'})

    return weather


def update_contact_city(contact, new_city):
    old_city = contact.city
    contact.city = new_city
    contact.save()

    if new_city != old_city:
        fetch_coords_background(contact.id)
    