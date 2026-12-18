import requests
from send_email import send_email

api_key = "b40f27ae75064dc094cf3922faS58eda"
url = (
    "https://newsapi.org/v2/top-headlines?"
    "category=business&"
    "language=en&"
    "pageSize=8&"
    "sortBy=publishedAt&apiKey=" + api_key
)

# Make request
request = requests.get(url)

# Get a dictionary with data
content = request.json()
print(content)

# AI summarizing the news
body = ""

body = body.encode("utf-8")
send_email(message=body)