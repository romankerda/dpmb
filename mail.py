import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage

def send_mail(body, file_paths):

    subject = 'Esketit'
    sender_email = os.getenv('NAME')
    sender_pass = os.getenv('PASSW_MAIL')
    receiver_email = os.getenv('NAME')

    # Create a MIMEMultipart email, related for embedding inline images
    message = MIMEMultipart('related')
    message["From"] = sender_email
    message["To"] = receiver_email
    message["Subject"] = subject

    # Create the alternative part for HTML
    msg_alternative = MIMEMultipart('alternative')
    message.attach(msg_alternative)

    # Start constructing the HTML body
    html_body = f"""
    <html>
        <body>
            <div class="l2" style="padding-bottom: 0px;">
                {body}<br>"""

    # Embed each image inside the div as an inline image in the HTML
    if file_paths is not None:
        for i, file_path in enumerate(file_paths):
            with open(file_path, "rb") as img_file:
                img_data = img_file.read()
                # Create a MIMEImage for each image
                img = MIMEImage(img_data)
                img.add_header("Content-ID", f"<image{i}>")
                message.attach(img)
                # Add an img tag to the HTML body inside the div
                html_body += f'<img src="cid:image{i}" alt="Image {i}"><br>'

    html_body += """
            </div>
        </body>
    </html>
    """

    # Attach the HTML body with images
    msg_alternative.attach(MIMEText(html_body, "html"))

    # Send the email
    session = smtplib.SMTP('smtp.gmail.com', 587)
    session.starttls()
    session.login(sender_email, sender_pass)
    text = message.as_string()
    session.sendmail(sender_email, receiver_email, text)
    session.quit()
