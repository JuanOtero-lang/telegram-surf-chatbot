import openmeteo_requests
from openmeteo_sdk.Variable import Variable
from geopy.geocoders import Nominatim
import certifi
import ssl


def get_latitude_longitude(location: str) -> dict:
    """ This function returns the latitude and longitude of a location
    specified by the user.

    Arguments:
        location (str): the name of the location.

    Returns:
        dict: a dictionary containing the latitude and longitude of the
        location.
    """

    ctx = ssl.create_default_context(cafile=certifi.where())
    geolocator = Nominatim(user_agent="my_app", ssl_context=ctx)
    coordinates = geolocator.geocode(location)
    if coordinates:
        return {
            "latitude": coordinates.latitude,
            "longitude": coordinates.longitude
        }
    else:
        return {}


def get_surf_conditions(latitude: float, longitude: float) -> dict:
    """
    This function returns real-time surf conditions for a given latitude
    and longitude.

    Arguments:
        latitude (float)
        longitude (float)

    Returns:
        dict: a dictionary containing real-time surf conditions, which
        were obtained via the Open-Meteo API.
    """

    om = openmeteo_requests.Client()
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": ["wave_height", "wave_direction", "wave_period",
                    "wind_wave_direction", "swell_wave_height",
                    "swell_wave_direction", "swell_wave_period",
                    "sea_level_height_msl", "sea_surface_temperature"
                    ]
    }
    responses = om.weather_api("https://marine-api.open-meteo.com/v1/marine", params=params)
    response = responses[0]

    current = response.Current()
    current_variables = list(map(lambda i: current.Variables(i), range(0, current.VariablesLength())))
    current_wave_height = next(filter(lambda x: x.Variable() == Variable.wave_height, current_variables))
    current_wave_direction = next(filter(lambda x: x.Variable() == Variable.wave_direction, current_variables))
    current_wave_period = next(filter(lambda x: x.Variable() == Variable.wave_period, current_variables))
    current_wind_wave_direction = next(filter(lambda x: x.Variable() == Variable.wind_wave_direction, current_variables))
    current_swell_wave_height = next(filter(lambda x: x.Variable() == Variable.swell_wave_height, current_variables))
    current_swell_wave_direction = next(filter(lambda x: x.Variable() == Variable.swell_wave_direction, current_variables))
    current_swell_wave_period = next(filter(lambda x: x.Variable() == Variable.swell_wave_period, current_variables))
    current_sea_level_height_msl = next(filter(lambda x: x.Variable() == Variable.sea_level_height_msl, current_variables))
    current_sea_surface_temperature = next(filter(lambda x: x.Variable() == Variable.sea_surface_temperature, current_variables))

    return {

    "wave_height": current_wave_height.Value(),
    "wave_direction": current_wave_direction.Value(),
    "wave_period": current_wave_period.Value(),
    "wind_wave_direction": current_wind_wave_direction.Value(),
    "swell_wave_height": current_swell_wave_height.Value(),
    "swell_wave_direction": current_swell_wave_direction.Value(),
    "swell_wave_period": current_swell_wave_period.Value(),
    "sea_level_height_msl": current_sea_level_height_msl.Value(),
    "sea_surface.temperature": current_sea_surface_temperature.Value()
   }


