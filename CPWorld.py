import requests
from urllib.parse import urlencode
import json
from mpl_toolkits.basemap import Basemap
import matplotlib.pyplot as plt
from geopy.geocoders import Nominatim
import streamlit as st
from streamlit_folium import st_folium
import folium


def get_users():
    print("Fetching data from Codeforces...")
    method = "user.ratedList"
    endpoint = f"https://codeforces.com/api/{method}"
    params = {'activeOnly': True}
    url = f"{endpoint}?{urlencode(params)}"
    
    try: 
        res = requests.get(url)
        if res.status_code in range(200, 299):
            data = res.json()['result']
            print('Finished fetching..')
            return data
    except:
            print("Oops! Error occured while fetching data from codeforces..")
    return []

def build(ranks, file='data.json'):
    data = get_users()
    with open(file, 'w') as outfile:
        json.dump(data, outfile, indent=4)
    
    with open(file) as data:
        programmers = json.load(data)
        if len(programmers) == 0:
            print('Nothing to Geocode..')
            return
        li = []
        print('...Geocoding started...')
        for programmer in programmers:
            if programmer['rank'] not in ranks:
                continue
            city, country = programmer.get('country'), programmer.get('city')
            address = ((city + ", ") if city is not None else "") + (country if country is not None else "")
            if address != "":
                print('Geocoding' + ' ' + programmer['handle'] + ' ' + 'address..')
                try:
                    geolocator = Nominatim(user_agent="http")
                    location = geolocator.geocode(address)
                    li.append({
                        **programmer,
                        'location': { 'latitude': location.latitude, 'longitude': location.longitude }
                    })
                except:
                    print(f"Oops! Error occured while fetching {programmer['handle']} location..")
        with open(file, 'w') as f:
            f.write(json.dumps(li, indent = 4))
        print('...Geocoding finished...')
    plot(ranks, file)

def plot(ranks, file='./data_extracts/data.json'):
    color = {
        'legendary grandmaster': 'red',
        'international grandmaster': 'red',
        'grandmaster': 'red',
        'international master': 'yellow',
        'master': 'yellow',
        'candidate master': 'magenta',
        'expert': 'blue',
        'specialist': 'cyan',
        'pupil': 'green',
        'newbie': 'white'
    }

    programmers = []
    with open(file) as data:
        programmers = json.load(data)

    if len(programmers) == 0:
        st.write("Nothing to plot..")
        return

    st.title("Competitive Programming World!")

    # Create a folium map
    m = folium.Map(location=[0, 0], zoom_start=2)

    for programmer in programmers:
        if programmer['rank'] not in ranks:
            continue
        latitude = programmer['location']['latitude']
        longitude = programmer['location']['longitude']
        rank = programmer['rank']
        folium.Marker(
            location=[latitude, longitude],
            popup=f"{programmer['handle']} ({rank})",
            icon=folium.Icon(color=color[rank])
        ).add_to(m)

    # Display the map in Streamlit
    st_folium(m, width=700, height=500)

while(True):
    command = input("Input command: ").lower()
    if command == 'exit':
        break
    initials = {
        'lg': 'legendary grandmaster', 
        'ig': 'international grandmaster', 
        'g': 'grandmaster', 
        'im': 'international master', 
        'm': 'master', 
        'cm': 'candidate master', 
        'e': 'expert', 
        's': 'specialist', 
        'p': 'pupil', 
        'n': 'newbie'
    }
    if len(command.split()) >= 2:
        command, *ranks = command.split()
        if(command == 'build' or command == 'plot'):
            li = []
            for rank in ranks:
                if rank in initials:
                    li.append(initials[rank])
                else:
                    print("Rank initials didn't match..")
                    break
            else:
                eval(command+'(li)')
        else:
            print('Bad parameters!')
    else:
        print('Bad parameters!')
