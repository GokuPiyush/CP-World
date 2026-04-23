import json
import datetime

# import requests
import folium
# from geopy.geocoders import Nominatim
from folium.plugins import HeatMap, MarkerCluster
import streamlit as st
from streamlit_folium import st_folium

# Moved the data fetching logic to a separate file
import fetch_data

# Define color coding for different types of coders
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

# Step 2 & 3: Plot users

# Fetch user data using the new module
data = fetch_data.get_user_data()

# Streamlit app title
st.title("Codeforces Users Visualization Dashboard")

# Sidebar for visualization selection
visualization_type = st.sidebar.selectbox(
    "Select Visualization Type:",
    ("Heatmap", "Markers")
)

# Sidebar for selecting coder categories
coder_categories = st.sidebar.multiselect(
    "Select Coder Categories:",
    options=list(color.keys()),
    default=["legendary grandmaster"]
)

# Display the last updated timestamp at the top of the sidebar
last_updated = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
st.sidebar.write(f"**Data Last Updated:** {last_updated}")

# Filter data based on selected categories
filtered_data = [
    user for user in data[:]  # limit for testing
    if user.get('rank', 'newbie').lower() in coder_categories
]

# Prepare data for the heatmap
heat_data = []
for user in filtered_data:
    lat, long = user.get('location').get('latitude'), user.get('location').get('longitude')
    heat_data.append([lat, long])

# Create a folium map
map_ = folium.Map(location=[20, 0], zoom_start=2)

if visualization_type == "Heatmap":
    # Add heatmap layer
    HeatMap(heat_data).add_to(map_)
elif visualization_type == "Markers":
    # Add marker clustering
    marker_cluster = MarkerCluster().add_to(map_)
    for user in filtered_data:
        lat, long = user.get('location').get('latitude'), user.get('location').get('longitude')
        rank = user.get('rank', 'newbie').lower()  # Default to 'newbie' if rank is missing
        marker_color = color.get(rank, 'white')  # Default to 'white' if rank is not in color mapping

        # Create a popup with all user details
        popup_content = "<br>".join([f"{key}: {value}" for key, value in user.items()])

        folium.Marker(
            [lat, long],
            popup=folium.Popup(popup_content, max_width=300),
            icon=folium.Icon(color=marker_color)
        ).add_to(marker_cluster)

# Display the map in the Streamlit app
st_folium(map_, width=700, height=500)