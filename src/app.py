import os
from bs4 import BeautifulSoup
import requests
import time
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

def date_formatter(date):
  date_splitted = date.split()
  return f"{date_splitted[2]}-{datetime.strptime(date_splitted[1], '%B').month }-{date_splitted[0]}"

url = "https://en.wikipedia.org/wiki/List_of_Spotify_streaming_records"
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'}

response = requests.get(url, headers=headers)

if response.status_code == 200:
  print("La petición ha ido bien")
  soup = BeautifulSoup(response.text, "html.parser")
else:
  print("La petición ha ido mal")
  print(response.status_code)

wikipedia_tables = soup.find_all("table")
wikipedia_most_heared_songs_table = wikipedia_tables[0]
data = []
song_list = []
data_list = []
aux_dict = {}
df = ""

for cell in wikipedia_most_heared_songs_table.tbody.find_all("tr")[1:]:

  for os in cell.find("th").find_all("a"):
    song_list.append(os.text.strip())

  for td in cell.find_all("td")[1:4]:
    data_list.append(td.text)
  data.append(data_list)
  data_list=[]


for i in range (0, len(song_list)):
  aux_dict = {
    "Song": song_list[i],
    "Artist": data[i][0],
    "Streams": data[i][1]+" Billions",
    "Release_date": date_formatter(data[i][2])
    }
  data_list.append(aux_dict)
  aux_dict.clear


  #Creando la tabla de las canciones
conn = sqlite3.connect('../data/database.db')
cursor = conn.cursor()
var_query = ""

# Crear una tabla llamada 'usuarios'
cursor.execute('''
DROP TABLE IF EXISTS songs_ranking;
               ''')

cursor.execute('''
CREATE TABLE songs_ranking (
    rank_id INTEGER PRIMARY KEY AUTOINCREMENT,
    song TEXT,
    artist TEXT,
    streams TEXT,
    release_date DATE
);
''')


# Insertando las canciones
for datal in data_list:
    try:
        var_query = f'''INSERT INTO songs_ranking (song, artist, streams, release_date) VALUES ("{datal['Song']}", "{datal['Artist']}", "{datal['Streams']}", "{datal['Release_date']}")'''
        cursor.execute(var_query)

    except Exception as error:
        print(error)

cursor.execute("SELECT * FROM songs_ranking")

users = cursor.fetchall()

# Imprimir los resultados
for user in users:
 print(user)
 
# Guardar los cambios
conn.commit()
conn.close()


#Modifico los datos en una lista para transformarla en dataframe
count = 1
data_list_to_df = []

for datal in data_list:

    aux_dict = {
    "Rank": count,
    "Song": datal["Song"],
    "Artist": datal["Artist"],
    "Streams": float(datal["Streams"].split()[0]),
    "Release_date": datal["Release_date"],
    "Release_month": datal["Release_date"].split("-")[1]

    }
    count+=1

    data_list_to_df.append(aux_dict)
    aux_dict.clear

df = pd.DataFrame(data_list_to_df)

df_values = df['Release_month'].value_counts().sort_index()
month_list = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic']

plt.figure(figsize=(12,5))
plt.plot(df_values.index, df_values.values, marker='o', linewidth=2, color="brown")
plt.xticks(range(0,12), month_list)
plt.xlabel("Mes")
plt.ylabel("Cantidad de canciones")
plt.title("Tendencia anual total de los <top 100 más reproducidos> de spotify")
plt.grid(alpha=1)
plt.show()


df['Release_month'] = pd.to_numeric(df['Release_month'], downcast='integer', errors='coerce')
df_ordered_by_month = df.sort_values(by = 'Release_month', ascending=True)

plt.figure(figsize=(15, 15))
sns.set_style("darkgrid")
sns.scatterplot( data=df_ordered_by_month, x="Release_month", y="Artist", marker='o', s=40, color="red").set(title="Gráfico de dispersión", xticks=(range(1, 13)), xticklabels=month_list, xlabel="Mes de lanzamiento", ylabel="Artistas")

plt.show()


streams_per_artist = df.groupby("Artist")["Streams"].sum().sort_values()

plt.figure(figsize=(12, 15))

plt.barh(streams_per_artist.index, streams_per_artist.values)

plt.title("Gráfico de barras de Artistas")
plt.xlabel("Cantidad de reproducciones (miles de millones)")
plt.ylabel("Artistas")
plt.xticks(range(round(streams_per_artist.values.min()), round(streams_per_artist.values.max()+1)))

plt.show()