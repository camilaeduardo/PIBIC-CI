import json
import pandas as pd

with open('Dados/CI.json', 'r') as f:
    data = json.load(f)

codigos = []

data = data['subjects']
for cadeira in data.keys():
    if data[cadeira]['preferencias']['Laboratório'] == 10:
        codigos.append(cadeira.split('-')[0])

df = pd.ExcelFile('Dados/Dados_CI.xlsx').parse('Turmas')

df['Sala'] = df['Codigo'].apply(lambda x: 'Lab' if x in codigos else 'Normal')

with pd.ExcelWriter('Dados/Dados_CI.xlsx', engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
    df.to_excel(writer, sheet_name='Turmas', index=False)