import os

# Set to directory
new_directory = ""
os.chdir(new_directory)

# Confirm that correct directory is set
current_directory = os.getcwd()
print(current_directory)

# Import libraries
import requests
import json
import urllib
import time

# Function to update .auth file
def update_auth_file(new_id_code, file_path='config/.auth'):
    # Read the current content of the file
    with open(file_path, 'r') as file:
        content = file.read()
    
    # Replace the old id_code with the new one, splitting on space
    new_content = content.split(' ')[0] + f" {new_id_code}"
    
    # Write the updated content back to the file
    with open(file_path, 'w') as file:
        file.write(new_content)
    
    print(f"Auth file updated with new id_code")

    # Get idToken from browser using the below link and input into the update_auth_file function below
    # https://analysis.conveyal.com/session
update_auth_file("")

# Read json file with analysis IDs to download
config = json.load(open('config/projects.json'))

# Authorization header with idToken copied from https://analysis.conveyal.com/session
token = open('config/.auth').readline().strip()
headers = {
    'Authorization': token
}
baseUrl = 'https://api.conveyal.com/api/regional/'

for analysisId in config['analysisIds']:
    
    print('Processing ' + analysisId)

# Loop over analysis ids
for analysisId in config['analysisIds']:
    
    print('Processing ' + analysisId)
    status = 202;
    
    while (status == 202):
        resultUrl = baseUrl + analysisId + '/all'
        # Request a signed S3 url from the Conveyal API
        r = requests.get(resultUrl, headers = headers, verify = False)
        if r.status_code == 403:
            print('Unauthorized access. Your authorization token may be invalid or expired.')
            
        elif r.status_code == 404:
            print('Results not found. Check your analysisId values')
        
        elif r.status_code == 202:
            print(r.text + ' Retrying in 15 seconds.')
            time.sleep(15)
        
        elif (r.status_code != 200):
            print('Error: ' + r.text)
        
        status = r.status_code
            
    if (status == 200):
        zipRequest = requests.get(r.json()['url'], verify = False)

        # Save result to a local .zip file
        with open('results/'  + analysisId + '.zip', 'wb') as f:
            for chunk in zipRequest.iter_content(chunk_size=128):
                f.write(chunk)
            f.close()
