from pysat.card import *
from pysat.formula import *
from pysat.solvers import *
from grille_to_dimacs import *


n = conversion("grille_8x8.csv", "grille_8x8.txt")

grille_depart = CNF(from_file='grille_8x8.txt') # On récupère la grille pré-remplie au format DIMACS


Lignes = [] # Création du tableau de lignes de la grille
cell = 1
while(cell <= n*n):
    Ligne = []
    for i in range(0, n):
        Ligne.append(cell)
        cell = cell + 1
    Lignes.append(Ligne)

Colonnes = [] # Création du tableau de colonnes de la grille
for i in range (0, n):
    Colonne = []
    cell = i+1
    for j in range(0, n):
        Colonne.append(cell)
        cell = cell + n
    Colonnes.append(Colonne)


top_id = n*n # Utilisation d'un top_id pour éviter "d'écraser" les variables correspondant aux cellules de la grille

cnf = CNF()  # Création d'une nouvelle CNF pour les deux contraintes suivantes
 
# Contrainte: Il doit y avoir autant de 1 que de 0 dans chaque ligne
for Ligne in Lignes:
    regle_ligne = CardEnc.equals(Ligne, bound= int(n/2), top_id=top_id)
    cnf.extend(regle_ligne.clauses)
    top_id = regle_ligne.nv     # Mise à jour du top_id

# Contrainte: Il doit y avoir autant de 1 que de 0 dans chaque colonne
for Colonne in Colonnes:
    regle_col = CardEnc.equals(Colonne, bound= int(n/2),top_id=top_id)
    cnf.extend(regle_col.clauses)
    top_id = regle_col.nv       # Mise à jour du top_id


formula = None #Création d'une formule "générale" vide que l'on va remplir en itérant

# Contrainte: Si deux cases x et y sont horizontalement identiques, la troisième z doit être différente
for Ligne in Lignes:
    for i in range(n-2):
        x, y, z = Atom(Ligne[i]), Atom(Ligne[i+1]), Atom(Ligne[i+2])

        f = Implies(Equals(x,y), Neg(Equals(x,z)))  # (x = y) --> (x != z)

        formula = f if formula is None else formula & f   # On rajoute la formule que l'on vient d'écrire à la formule générale (en faisant une conjonction qui correspond au "pour tout")


# Contrainte: Si deux cases x et y sont verticalement identiques, la troisième z doit être différente
for Colonne in Colonnes:
    for i in range(n-2):
        x, y, z = Atom(Colonne[i]), Atom(Colonne[i+1]), Atom(Colonne[i+2])

        f = Implies(Equals(x,y), Neg(Equals(x,z)))

        formula = formula & f                           # On rajoute la formule que l'on vient d'écrire à la formule générale (en faisant une conjonction qui correspond au "pour tout") 


# Contrainte: Aucune ligne identique. Pour chaque couple de lignes i=/=i_2 il existe une colonne j, telle que Xi,j =/= Xi_2,j
for i in range(0,n-1):
    for i_2 in range(i+1, n):
        f = None
        for j in range(0, n):
            x,y = Atom(Lignes[i][j]), Atom(Lignes[i_2][j])                # Xi,j = x et Xi',j = y
            f = Neg(Equals(x,y)) if f is None else f | Neg(Equals(x,y))         # La disjonction correspond au "il existe"
        
        formula = formula & f       # On rajoute cette disjonction à la formule totale (en faisant une conjonction qui correspond au "pour tout")

# Contrainte: Aucune colonne identique. Pour chaque couple de colonnes j=/=j_2 il existe une ligne i, telle que Xi,j =/= Xi,j_2
for j in range(0,n-1):
    for j_2 in range(i+1, n):
        f = None
        for i in range(0, n):
            x,y = Atom(Colonnes[i][j]), Atom(Colonnes[i_2][j])
            f = Neg(Equals(x,y)) if f is None else f | Neg(Equals(x,y))

        formula = formula & f


with Solver(name='glucose3', bootstrap_with= cnf & formula & grille_depart) as solver:

    if solver.solve():
        model = solver.get_model()
        tableau = []
        for i in model:                     # Récupération du modèle proposé par le solver, en ne gardant que les variables correspondant aux cellules de la grille
            if (1 <= i <= n*n):             # C'est à dire les variables valant entre 1 et n*n
                tableau.append(i-1)

        grille = []                         # Création d'une grille de n*n cellules valant 0
        for i in range(0,n):
            l = []
            for j in range(0,n):
                l.append(0)
            grille.append(l)

        for chiffre in tableau:
            grille[chiffre//n][chiffre % n] = 1

        for ligne in grille:                # Impression de la grille solution
            print(ligne)

    else:
        print("Insatisfiable.")


