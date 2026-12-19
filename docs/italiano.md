# ABYSS in cinque minuti

Apri [la demo scaricata](../demo/index.html) nel browser. Funziona anche con il
computer scollegato da Internet.

## La prima missione

1. In **Eco abissale** guarda i 12 punti. Quattro scenari confermano che il
   mittente abbia una copia integra, otto lo escludono.
2. Alla domanda sulla firma di IRIS rispondi **No**. Rimangono sei scenari.
3. Sul disco di NOX scegli **Sì**. Rimangono due scenari, entrambi favorevoli.
   Seleziona un punto per vedere i valori delle singole ipotesi.
4. Scegli **Sì** anche per il disco di IRIS. La regola della copia unica entra
   in conflitto con le letture. L’analisi mostra come riprodurre il conflitto.
5. Premi **Annulla** ed esporta il JSON. Puoi controllare il file con
   `./run replay cases/echo.json /percorso/scenario.json` dalla cartella ABYSS.

Il costo diretto di cinque crediti e il piano adattivo da tre crediti sono
valori di esempio. Sposta il cursore sotto tre per vedere come reagisce il
pianificatore quando il budget è insufficiente.

## Due esperimenti diversi

In **Tracce gemelle** scegli la domanda sul campione. Le misure disponibili
non registrano il contenuto del veicolo. ABYSS mostra una coppia di scenari che
nessun sensore disponibile può distinguere, anche con un budget illimitato.

In **Ultimo ponte** disattiva l’alimentazione. La risposta sulla trasmissione
è già determinata anche se non conosci lo stato dei relè.

## Che cosa rimane salvato

Il browser lavora in memoria. Cambiando caso conservi le scelte nella stessa
scheda. Ricaricando la pagina riparti da zero. **Esporta JSON** salva le
letture attive, la domanda, il budget e l’identificatore del caso. La CLI
offre anche una cronologia persistente con rami indipendenti e confronti tra
revisioni. Vedi gli [esempi con SQLite](../README.md#reversible-investigations).

## Avvio dal pacchetto

Estrai l’archivio mantenendo affiancate le quattro cartelle. Con Python 3.11
o superiore puoi usare i sorgenti direttamente dalla cartella `abyss`.

```sh
./run ask cases/echo.json archive --tree
./run replay cases/echo.json demo/scenario.json
./verify
```

Se il gestore degli archivi ha rimosso i permessi di esecuzione, ripristinali
con `chmod +x run verify build-demo`. Per usare il comando installato in un
ambiente virtuale, esegui `python3 -m pip install --no-index ../wheels/*.whl`.
