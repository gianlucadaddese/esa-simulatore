# Documentazione: simulazione e ricerca sequenze di piega

Questo progetto contiene due flussi utili e complementari:

- **Simulatore** (`simulator/sim.py`): permette di eseguire e verificare una sequenza di pieghe.
- **Risolutore inverso ad albero** (`risolutore albero_reverse.py`): esplora lo spazio degli stati per trovare sequenze valide di piega.

---

IN FONDO A QUESTO FILE CI SONO LE ISTRUZIONE SU COME DEFINIRE IL PEZZO IN sheet.py

## 1) Come provare una sequenza di piega dal simulatore

### File coinvolto
- `simulator/sim.py`

### Avvio
Dal root del progetto:

```powershell
python simulator/sim.py
```

Nel file, il `main` esegue `run_sequence_manual(...)` con una lista di indici piega.

Esempio presente nel codice:

```python
sim.run_sequence_manual([14, 7, 17, 15, 16, 8, 3, 5, 6, 4, 9, 10, 12, 1, 2, 13, 11])
```

Per testare la tua sequenza, sostituisci la lista con quella desiderata.

### Controlli da tastiera nel simulatore
Durante l'esecuzione:

- `B`: avanza di uno step della sequenza.
  - Prima pressione: prepara la piega (set della piega corrente).
  - Seconda pressione: esegue effettivamente la piega.
- `I`: inverte il pezzo.
- `R`: resetta stato foglio e indice sequenza.

### Feedback collisione
In alto a sinistra compare:

- `GOOD`: nessuna collisione con utensili.
- `COLLISION`: intersezione con punch o die.

Il controllo collisione è eseguito in `Press.test_collision(...)` tramite intersezione geometrica tra il profilo lamiera e i poligoni macchina.

---

## 2) Come usare il risolutore inverso ad albero

### File coinvolto
- `risolutore albero_reverse.py`

### Idea del metodo
Il solver costruisce un grafo orientato (`networkx.DiGraph`) degli stati binari di piega:

- ogni bit rappresenta una piega (1 = piegata, 0 = non piegata);
- si parte dallo stato completamente piegato (`111...111`);
- si prova a "spiegare" una piega per volta (`1 -> 0`);
- una transizione è mantenuta solo se fisicamente valida (nessuna collisione), verificata dal simulatore (`Simulator.check_unbend(...)`).

Poi vengono eliminati i rami sterili (nodi senza cammino utile verso lo stato finale) e si estraggono percorsi validi.

### Avvio
Dal root del progetto:

```powershell
python "risolutore albero_reverse.py"
```

### Parametri principali
Nel file sono configurati:

- `n_pieghe = 17`: numero totale pieghe del pezzo.
- `n_soluzioni = 1000`: quante soluzioni casuali estrarre dal grafo.

### Output
Lo script stampa a console liste di indici piega, in ordine operativo dal pezzo spiegato al pezzo piegato.

Ogni lista stampata rappresenta una **sequenza valida** trovata dal solver.

---

## 3) Nota importante: "tutte le diverse sequenze"

L'approccio ad albero supporta la ricerca completa delle sequenze, ma nello script attuale:

- viene eseguito un campionamento random dei cammini (`find_random_path(...)`);
- quindi potresti ottenere duplicati o non coprire tutte le soluzioni se `n_soluzioni` e la strategia di estrazione non sono esaustivi.

Per ottenere davvero **tutte** le sequenze diverse, va enumerato l'insieme completo dei cammini dal nodo start al nodo finale (ad esempio con funzioni di path enumeration su `networkx`) e poi deduplicato.

---




## ) Come definire il pezzo in `sheet.py`

### File coinvolto
- `simulator/sheet.py`

La geometria del pezzo e' definita nella classe `Sheet`, principalmente in `__init__`.

### Parametri da modificare
Nel file trovi:

```python
self.segments = np.array([...], dtype=np.float32)
self.angles = np.array([...], dtype=np.float32)
```

- `segments`: lunghezze dei tratti consecutivi della lamiera (profilo sviluppato).
- `angles`: angoli di piega tra i tratti.

### Regola fondamentale sulle dimensioni
Se hai `N` segmenti, devi avere `N-1` angoli.

Motivo: ogni piega e' tra due segmenti consecutivi.

### Convenzione del segno degli angoli
Nel modello attuale:

- valore positivo/negativo indica verso della piega;
- il codice normalizza e usa questi segni in `set_piece(...)` e `bend(...)`.

Quindi e' importante mantenere coerenza di segno tra le pieghe lungo il profilo.

### Esempio pratico (pezzo semplice)
Puoi sostituire i valori con un esempio ridotto:

```python
self.segments = np.array([50, 30, 20, 20, 30, 50], dtype=np.float32)
self.angles = np.array([90, -90, 90, -90, 90], dtype=np.float32)
```

In questo caso:

- segmenti = 6
- pieghe/angoli = 5 (corretto)
- gli indici piega validi saranno da `1` a `5`.

### Impatto su simulatore e solver
- `simulator/sim.py`: la sequenza passata a `run_sequence_manual(...)` deve usare indici compatibili con il nuovo numero di pieghe.
- `risolutore albero_reverse.py`: aggiorna `n_pieghe` al numero di angoli (cioe' `len(self.angles)` del pezzo).

### Check rapido dopo modifica
1. Avvia `python simulator/sim.py`.
2. Prova una sequenza corta coerente con il nuovo range indici.
3. Se usi il solver, esegui `python "risolutore albero_reverse.py"` dopo aver aggiornato `n_pieghe`.
