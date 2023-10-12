import requests
from square.client import Client
from pprint import pprint

client = Client(
    access_token= 'EAAAEJGftLrMjJpHObZnrwTpl-1ng5X-83a706OcepyWz1qOUh9-hxZQ4SX073Cg',
    environment='sandbox'
)

class InventoryManagement:
    def __init__(self):
        pass

    @staticmethod
    def listCatalog():
        itemIds = []
        result = client.catalog.list_catalog()
        if result.is_success():
            print(result.body)
            for i in result.body["objects"]:
                pprint(i)
                print('=======================================')
                try: 
                    pprint(i['item_data']['variations'][0]['id'])
                    itemIds.append(i['item_data']['variations'][0]['id'])
                except Exception as e: 
                    print(e)
        elif result.is_error():
            print(result.errors)
        return itemIds
    
    @staticmethod
    def getItemInventory(itemId):
        result = client.inventory.retrieve_inventory_count(
            catalog_object_id = "4WXC2VPKPNLAKTWBWXP75FF5",
            location_ids = "L51MDNKKBD38E"
        )

        if result.is_success():
            print(result.body)
            return result.body
        elif result.is_error():
            print(result.errors)
    

# InventoryManagement.getOrderIdfromRefund('a')
# itemIds = InventoryManagement.listCatalog()
# print(itemIds)
# InventoryManagement.getItemInventory('WISBFOIERVGFH7XY7HBPRCEX')
# InventoryManagement.listLocations()
# InventoryManagement.listPayments()
# InventoryManagement.refundPayment()
# print('start')
# InventoryManagement.listRefunds()
# print('end')
# InventoryManagement.getItemInventory('SSGCEVVVACM5MCBOCFTXCBDN')
result = InventoryManagement.listCatalog()
for i in result: 
    itemInventory = InventoryManagement.getItemInventory(i)
    print(itemInventory)
