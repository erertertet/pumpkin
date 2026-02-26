
"""
Model Objectives:

Primary Goals:
1. Design a grid-based constraint satisfaction model to represent an ecosystem layout
2. Allocate four mutually exclusive cell types (stem, carpet, water, dirt) to each grid position
3. Enforce spatial dependencies ensuring ecological viability

Constraints:
1. Mutual Exclusivity: Each cell must be exactly one of the four types (sum = 1)
2. Water Access: All carpet and stem cells must have water access within Chebyshev distance 4
3. Ecosystem Viability: Minimum 1 stem cell and 1 carpet cell must exist in the grid

Solution Goals:
1. Find a feasible configuration satisfying all constraints using CP-SAT solver
2. Generate and display valid grid configuration as output
"""

from ortools.sat.python import cp_model

def init_grid(model, n, key):
    grid = []
    for i in range(n):
        row = []
        for j in range(n):
            cell = model.NewBoolVar(f'cell_{i}_{j}_{key}')
            row.append(cell)
        grid.append(row)
    return model, grid

# init four grid: stem, carpet, water, dirt

def init_grids(model, n):
    girds = {}
    model, girds['stem'] = init_grid(model, n, 'stem')
    model, girds['carpet'] = init_grid(model, n, 'carpet')
    model, girds['water'] = init_grid(model, n, 'water')
    model, girds['dirt'] = init_grid(model, n, 'dirt')
    return model, girds

# add constraints, all grid must be mutually exclusive, and each cell must be one of the four types

model = cp_model.CpModel()
n = 5

model, grids = init_grids(model, n)
for i in range(n):
    for j in range(n):
        model.Add(
            grids['stem'][i][j] + 
            grids['carpet'][i][j] + 
            grids['water'][i][j] + 
            grids['dirt'][i][j] == 1
        )

# for each carpet, there must be a water cell within a distance of 4
for i in range(n):
    for j in range(n):
        water_cells = []
        for x in range(max(0, i-4), min(n, i+5)):
            for y in range(max(0, j-4), min(n, j+5)):
                water_cells.append(grids['water'][x][y])
        has_water = model.NewBoolVar(f'has_water_{i}_{j}')
        model.Add(sum(water_cells) >= 1).OnlyEnforceIf(has_water)
        model.Add(sum(water_cells) < 1).OnlyEnforceIf(has_water.Not())
        model.AddImplication(grids['carpet'][i][j], has_water)
        model.AddImplication(grids['stem'][i][j], has_water)


# test constraint of for having at least 1 stem and at least 1 carpet
model.Add(sum(grids['carpet'][i][j] for i in range(n) for j in range(n)) >= 1)
model.Add(sum(grids['stem'][i][j] for i in range(n) for j in range(n)) >= 1)


# solve the model
solver = cp_model.CpSolver()
status = solver.Solve(model)
if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
    for i in range(n):
        for j in range(n):
            cell_value = None
            for key in grids:
                if solver.Value(grids[key][i][j]) == 1:
                    cell_value = key[0].upper()  
                    # Use the first letter of the key as the cell value
                    break
            print(cell_value, end=' ')
        print()