# ABYSS · Inizia qui

Estrai l’archivio e apri [la demo](abyss/demo/index.html) con un browser.
Non è necessaria una connessione a Internet. Per provare il primo caso scegli
**No** e poi **Sì** nelle due verifiche suggerite.

- La [guida italiana](abyss/docs/italiano.md) spiega casi, controlli ed esportazione.
- Le cartelle `rift`, `parallax`, `strata` e `abyss` contengono i sorgenti.
- La cartella `wheels` contiene i quattro pacchetti per Python 3.11 o successivo.
- La cartella `history` conserva la cronologia Git di ciascun progetto.
- Il file `repositories.json` registra le revisioni incluse nell’archivio.

## Recuperare i repository Git

Dalla radice estratta, se vuoi esplorare i singoli commit, crea quattro copie
con la cronologia completa in una nuova cartella.

```sh
mkdir sviluppo
git clone history/rift.bundle sviluppo/rift
git clone history/parallax.bundle sviluppo/parallax
git clone history/strata.bundle sviluppo/strata
git clone history/abyss.bundle sviluppo/abyss
cd sviluppo/abyss
./verify
```

Per eseguire il motore senza installare nulla, dalla radice estratta usa

```sh
cd abyss
./run ask cases/echo.json archive --tree
```

RIS, ChronoWeave e NEXUS sono integrazioni facoltative e si installano
separatamente. La demo e i componenti principali funzionano senza questi progetti.
