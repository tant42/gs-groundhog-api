from fastapi import FastAPI, Request, Form
from fastapi.middleware.cors import CORSMiddleware
from urllib.request import urlopen
import json
import hashlib
import gstables

app = FastAPI()
origins = [
  "https://creator.gamesalad.com",
  "https://creator-beta.gamesalad.com",
  "https://arcade.gamesalad.com",
  "https://embed.gsrca.de",
  "https://local.gamesalad.com:8080"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Called when you use "Network Send Table To URL"
@app.post("/")
async def receive_table(request: Request, params: str = Form(...)):

  print("POST Request Received")
  
  # SHA1 hash check of param data - Param removed since HTML5 engine doesn't send the sig
  #
  #content_sig = hashlib.sha1(params.encode('utf-8')).hexdigest()
  #if content_sig != sig:
    # Failed security check
  #  return { "Status": "Failure" }
  
  # Parse the table
  table = gstables.parse_table(params)

  # Sample code, looks for the word "hello" on row 1.
  hello_row_index = gstables.table_search(table, "hello", "row", 1, 1, 4, "exact")
  print("Hello Found On: ", hello_row_index)

  # Print the table dictionary so you can see what's in it in the debug console
  # Here you would take the table data and do stuff with it like check a login, store analytics, etc.
  print(table)
  
  # Return success
  return {
    "Status": "Success"
  }


# Called when you use "Network Get Table From URL"
@app.get("/{table_id}")
async def send_table(table_id: str, year: int):
  print("GET Request Received")
  api_url = 'https://groundhog-day.com/api/v1/predictions?year=%d' % year
  api_resp = urlopen(api_url)
  api_json = api_resp.read().decode('utf-8')
  api_data = json.loads(api_json)

  table_data = [
    ['', 1, 1, 1, 2, 2],
    ['', 'Name', 'City', 'Country', 'Year', 'Shadow']
  ]
  for entry in api_data['predictions']:
    gh = entry['groundhog']
    table_data.append([
      gh['slug'],
      gh['name'],
      '%s, %s' % (gh['city'], gh['region']),
      gh['country'],
      str(entry['year']),
      str(entry['shadow'])
    ])

  # Table data is the 'rows' field of what parse_table produces
  # First row has type data
  # Second row has header labels
  # First column is row labels
  table = gstables.create_table(table_id, table_data)
  return table