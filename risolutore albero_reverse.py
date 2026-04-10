import math

import networkx as nx
import random
from networkx.drawing.nx_pydot import graphviz_layout
from matplotlib import pyplot as plt
from simulator.sim import *
from tqdm import tqdm



def find_random_path(graph, start, end,path = None):
    if path is None:
        path = [start]
    if start == end:
        return path
    else:
        random_neighbor = random.choice(list(graph.successors(start)))
        path = find_random_path(graph,random_neighbor,end,path+[random_neighbor])
    return path


def try_piega(state1,state2):
    action = 0
    for n,i in enumerate(state1):
        if i != state2[n]:
            action= n+1
            break
    sim=Simulator()

    state1 = [eval(x) for x in state1]
    result = sim.check_bend(state1,action)

    return  (not result[0]) and (not result[1])

def try_spiega(state1,state2):

    action = 0
    for n,i in enumerate(state1):
        if i != state2[n]:
            action= n+1
            break
    sim=Simulator()

    state1 = [eval(x) for x in state1]

    result = sim.check_unbend(state1,action)
    return  (not result[0]) and (not result[1])


def count1(n):
    binary = bin(n)
    return binary.count('1')

def cut_sterile_node (G,node):
    if len(list(G.successors(node))) == 0:
        predecessor  = list(graph.predecessors(node))
        G.remove_node(node)
        for node_pre in predecessor:
            if G.has_node(node_pre):
                cut_sterile_node(G, node_pre)



def cut_branches(G):
    to_remove = [node for node in G.nodes() if len(list(G.successors(node))) == 0]
    to_remove.remove(0)
    for node in to_remove:
        if G.has_node(node):
            cut_sterile_node(G,node)

"""
da togliere il fatto che si dia in input il numero di pieghe.
"""
n_pieghe  = 17
n_soluzioni = 1000

# nodes è una lista grande come il numero pieghe che all'interno contiene dizionari. Ogni linea verra poi riempita con
# gli elementi la cui ricostruzione binaria ha un numero di 1 pari al numeor di riga
# ogni elemente sarà caratterizzato da un True se viene raggiunto dalla visita del albero, False altrimenti


nodes = []
for i in range (n_pieghe+1):
    nodes.append({})
#inizializzo tutto a False
for numero in range(0,2**n_pieghe):
    nodes[count1(numero)][numero] = False
#ruoto il verso in modo che la cima sia quella completamente piegata e il fondo sia la partenza
nodes = nodes[::-1]
# inizializzo il nodo di partenza a True
nodes[0][2**n_pieghe-1] = True

# creo il grafo nx per inserirci i nodi
graph = nx.DiGraph()

for row in tqdm(nodes):
    for node in row.keys():
        if row[node] == True:
            graph.add_node(node)
            # funzioni per convertirlo in binario di dimensione adeguata
            binary = bin(node)[2:]
            binary = binary.zfill(n_pieghe)
            for num,b in enumerate(list(binary)):
                # provo a portare gli 1 a 0
                if b == "1":
                    new_state = binary
                    new_state = new_state[:num] + "0" + new_state[num+1:]
                    # controllo se è possibile passare al nuovo stato
                    if try_spiega(binary,new_state):

                        new_node = int(new_state,2)
                        graph.add_edge(node,new_node)
                        nodes[len(nodes)-count1(new_node)-1][new_node] = True

        else:
            continue

#pos = graphviz_layout(graph, prog="dot")

#nx.draw(graph , pos=pos, with_labels=True, node_size=1000)
#plt.show()

# cancello Ricorsivamente i nodi senza figli

cut_branches(graph)





solution = []
# soluzioni random

for i in range(n_soluzioni):
    sol = find_random_path(graph, (2**n_pieghe)-1,0,path = None)
    solution.append(sol)
'''
# 1 soluzione short path
solution.append(list(nx.shortest_path(graph, (2**n_pieghe)-1,0,weight=None)))
'''


# stampo a schermo le soluzioni portando il numero della piega e ribaltando per partire dal pezzo spiegato
for sol in solution:
    pieghe_num = []
    for num,p in enumerate(sol):
        if num == 0:
            pass
        else:
            pieghe_num.append(int(math.log2(abs(p-sol[num-1]))))
    pieghe_num.reverse()
    print([abs(x-n_pieghe) for x in pieghe_num])

exit()

pos = graphviz_layout(graph, prog="dot")
nx.draw(graph , pos=pos, with_labels=True, node_size=1000)
plt.show()