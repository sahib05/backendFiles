"""
Run:
"""
from mailjet_rest import Client
import os
api_key = 'a03f221f6a3cc459939a44ddd17b7e99'
api_secret ='0d199225a9c0ecb2688bcff5a4afbf48'
mailjet = Client(auth=(api_key, api_secret), version='v3.1')
data = {
  'Messages': [
				{
						"From": {
								"Email": "dr0ongta05@gmail.com",
								"Name": "Me"
						},
						"To": [
								{
										"Email": "rodhruv@gatech.edu",
										"Name": "You"
								}
						],
						"Subject": "My first Mailjet Email!",
						"TextPart": "Greetings from Mailjet!",
						"HTMLPart": "<h3>Dear passenger 1, welcome to <a href=\"https://www.mailjet.com/\">Mailjet</a>!</h3><br />May the delivery force be with you!"
				}
		]
}
result = mailjet.send.create(data=data)
print (result.status_code)
print (result.json())
