import json
import requests
import sqlite3
import datetime

def get_user_data():
    with open('data/data.json') as f:
        return json.load(f)

def fetch_and_update_database():
    conn = sqlite3.connect('data/cf_users.db')
    c = conn.cursor()

    # Create tables if they don't exist
    c.execute('''CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, handle TEXT, rank TEXT, latitude REAL, longitude REAL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS metadata (key TEXT PRIMARY KEY, value TEXT)''')

    # Fetch data from the API
    data = requests.get('https://codeforces.com/api/user.ratedList?activeOnly=true').json()

    # Clear existing user data
    c.execute('DELETE FROM users')

    # Insert new user data
    for user in data['result']:
        if 'location' in user:
            c.execute('INSERT INTO users (handle, rank, latitude, longitude) VALUES (?, ?, ?, ?)', 
                      (user['handle'], user.get('rank', 'newbie'), user['location']['latitude'], user['location']['longitude']))

    # Update the last updated timestamp
    c.execute('REPLACE INTO metadata (key, value) VALUES (?, ?)', ('last_updated', datetime.datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')))

    conn.commit()
    conn.close()