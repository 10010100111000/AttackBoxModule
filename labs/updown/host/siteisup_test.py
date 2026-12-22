import requests

print "Welcome to 'siteisup.ttp' application"
url = input("Enter URL here:")
page = requests.get(url)
if page.status_code == 200:
    print "Website is up"
else:
    print "Website is down"
