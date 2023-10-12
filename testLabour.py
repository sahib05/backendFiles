import requests
from square.client import Client
from pprint import pprint

client = Client(
    access_token= 'EAAAEJGftLrMjJpHObZnrwTpl-1ng5X-83a706OcepyWz1qOUh9-hxZQ4SX073Cg',
    environment='sandbox'
)

class labourManagement():
    def __init__(self):
        pass

    @staticmethod
    def listWages():
        result = client.labor.list_team_member_wages()

        if result.is_success():
            print(result.body)
        elif result.is_error():
            print(result.errors)

labourManagement.listWages()