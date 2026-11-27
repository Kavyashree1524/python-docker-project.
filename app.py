import requests

print("Hello! Welcome to Jenkins Docker Automation")

response = requests.get("https://httpbin.org/get")

print("Status Code:", response.status_code)
print("Docker Image Build Successful")
