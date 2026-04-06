import requests

url = "http://127.0.0.1:5000/predict"

files = {
    "image": open("test.jpg", "rb")
}

response = requests.post(url, files=files)

print("Status Code:", response.status_code)
print("Response:")
print("Status Code:", response.status_code)
print("Raw Response:")
print(response.text)