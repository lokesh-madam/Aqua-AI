import requests

# Login first to get session
session = requests.Session()
login_url = 'http://localhost:5000/login'
login_data = {'username': 'demo', 'password': 'demo123'}
response = session.post(login_url, data=login_data)
print(f"Login Status: {response.status_code}")

# Upload file
url = 'http://localhost:5000/batch_predict'
files = {'file': open('test_data.csv', 'rb')}
response = session.post(url, files=files)

print(f"Batch Predict Status: {response.status_code}")
if response.status_code == 200:
    if "Analysis Result" in response.text or "Potable" in response.text:
        print("✅ SUCCESS: Result page rendered correctly!")
    else:
        print("❌ FAILURE: Result page content missing or unexpected.")
        # print(response.text[:500]) # Debug
else:
    print("❌ FAILURE: Server returned error.")
    print(response.text)
