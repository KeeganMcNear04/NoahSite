import smtplib
from email.message import EmailMessage

#Blanket email sender
def sendMail(RecieverEmail, Message, Subject):
    #CHANGE LATER FOR DIFFERENT GMAIL
    SENDER_EMAIL = 'keegan.mcnear.04@gmail.com'
    APP_PASSWORD = 'psxb bqaj dhek etjq'
    RECEIVER_EMAIL = RecieverEmail
    msg = EmailMessage()
    msg.set_content(Message)
    msg['Subject'] = Subject
    msg['From'] = SENDER_EMAIL
    msg['To'] = RECEIVER_EMAIL
    try:
        # Connect to the SMTP server (Gmail in this case)
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.ehlo()
        server.starttls()
        server.login(SENDER_EMAIL, APP_PASSWORD)
        server.send_message(msg)
    except Exception as e:
        print(f'An error occurred: {e}')
    finally:
        server.quit()

#Formats client message and sends it out        
def formatClientContact(data):
    clientEmail = str(data[0])
    clientPhone = str(data[1])
    jobtype = (data[2])
    message = "Client " + clientEmail + " / " + clientPhone + " is requesting an " + jobtype + " job."
    sendMail(clientEmail, message, "Job Request")