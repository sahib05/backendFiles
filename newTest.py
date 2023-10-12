import requests
BASE_URL = 'http://127.0.0.1:5000'
response = requests.get(f'{BASE_URL}/get_inventory')
print(response)
print(response.json())