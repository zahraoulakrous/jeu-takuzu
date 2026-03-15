import csv

def conversion(csv_filename: str, dimacs_filename: str) -> int:

    with open(csv_filename, newline='') as csvfile:
        reader = list(csv.reader(csvfile, delimiter=','))

    j = sum(num in ['0', '1'] for row in reader for num in row) # Nombre de variables à mettre dans le DIMACS, ie, nombre de cases pré-remplies

    with open(dimacs_filename, "w") as grille:
            
        grille.write("p cnf " + str(j) + "\n")

        i = 1 # Numéro de la case courante, on commence par la case 1
        for row in reader:
            for num in row:
                if num == '1':
                    grille.write(str(i) + " " + '0'+ "\n")  # Si la case vaut 1, la valeur dimacs correspondante doit être positive
                    j = j+1
                if num == '0':
                    grille.write(str(-i)+ " " + '0' + "\n") # Si la case vaut 0, la valeur dimacs correspondante doit être négative
                    j = j+1
                i = i+1

    return(len(reader)) # Renvoie la taille de la grille (nombre de lignes dans 'reader')

        
