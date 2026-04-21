from flask import Flask
import json
import requests
import folium
from geopy import distance
import os
from dotenv import load_dotenv


def get_coordinates(apikey, address):
    url = "https://geocode-maps.yandex.ru/1.x"
    params = {
        "geocode": address,
        "apikey": apikey,
        "format": "json"
    }
    response = requests.get(url, params=params)
    response.raise_for_status()
    geo_objects = response.json()['response']['GeoObjectCollection']['featureMember']
    if not geo_objects:
        return None
    location = geo_objects[0]['GeoObject']['Point']['pos']
    longitude, latitude = location.split(" ")
    return latitude, longitude


def get_charging_stations():
    with open('charging_stations_by.json', 'r', encoding='utf8') as file:
        charging_stations = json.load(file)
    return charging_stations


def making_map(coordinates, sorted_stations):
    m = folium.Map(location=coordinates)
    folium.Marker(
        location = coordinates,
        tooltip = "Click me!",
        popup = "Timberline Lodge",
        icon = folium.Icon(color="green"),
    ).add_to(m)
    for sorted_station in sorted_stations:
        folium.Marker(
            [sorted_station["latitude"], sorted_station["longitude"]],
            tooltip = "Click me!",
            popup = "Mt. Hood Meadows",
            icon = folium.Icon(icon="cloud"),
        ).add_to(m)
    m.save("index.html")


def read_map():
    with open('index.html') as file:
        return file.read()


def main():
    charging_stations = get_charging_stations()
    load_dotenv()
    apikey = os.getenv("APIKEY")
    location = input("Где вы сейчас находитесь? ")
    coordinates = get_coordinates(apikey, location)
    all_stations_info = []
    for station in charging_stations:
        name = station["name"]
        latitude = station["latitude"]
        longitude = station["longitude"]
        station_coordinates = latitude, longitude 
        dist = distance.distance(coordinates, station_coordinates).km
        station_info = {
            'title': name,
            'distance': dist,
            'latitude': latitude,
            'longitude': longitude
        }
        all_stations_info.append(station_info)

    sorted_stations = sorted(all_stations_info, key=lambda x: x['distance'])[0:15]
    making_map(coordinates, sorted_stations)
    app = Flask(__name__)
    app.add_url_rule('/', 'station_map', read_map)
    app.run('0.0.0.0')


if __name__ == "__main__":
    main()