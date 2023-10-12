from twilio.rest import Client

account_sid = 'AC8ebeccaa1f0d7fedd43e6584c3b1c0a9'
auth_token = '863694006c97688808c71ea0abc3a786'
client = Client(account_sid, auth_token)

class contactManager():
    def __init__(self):
        pass

    def createMessage(self):
        pass


    def sendSMS(self, receiveNumber, messageBody):
        message = client.messages.create(
        from_='+18335696665',
        body = messageBody,
        to=str(receiveNumber)
        )
        return message.sid
    
    def sendEmail(self,receiveEmail, messageBody):
       pass 