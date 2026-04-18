import json
import glob

with open('Sem 2 Assignments/IS502 ML/AleksandrPetrunin_1251114137_NeuralNetworks.ipynb') as f:
    nb = json.load(f)
cells = nb['cells']

def load_cell(path):
    with open(path) as f:
        return json.load(f)

new_cells = [load_cell(f) for f in sorted(glob.glob('Sem 2 Assignments/IS502 ML/.cell*.json'))]
nb['cells'] = cells + new_cells

with open('Sem 2 Assignments/IS502 ML/AleksandrPetrunin_1251114137_NeuralNetworks.ipynb', 'w') as f:
    json.dump(nb, f, indent=1)
