# IPEM - Sistema Controllo Accessi (Modernizzato)

Questo progetto è una modernizzazione del sistema legacy basato su Flask. Ora utilizza:
- **Backend:** Node.js + Express + Prisma (SQLite)
- **Frontend:** React + Vite + Tailwind CSS
- **Containerizzazione:** Docker + Docker Compose

## Struttura del Progetto

- `/server`: API Backend e gestione database.
- `/client`: Frontend React moderno.
- `/server/scripts/importData.js`: Script per migrare i vecchi file .txt/.csv nel database SQLite.

## Avvio Rapido con Docker

Per avviare l'intero sistema:

```bash
docker-compose up -d --build
```

Il frontend sarà disponibile su `http://localhost`.
Le API saranno disponibili su `http://localhost:3001`.

## Migrazione Dati

Se desideri re-importare i dati dai file legacy:

1. Assicurati che i file `.txt` e `.csv` siano nella root del progetto.
2. Esegui:
```bash
cd server
npm run import-data
```

## Funzionalità

- **Dashboard:** Statistiche in tempo reale sui transiti.
- **Telecamere:** Visualizzazione dei log transiti targhe.
- **Pesate:** Registro pesate motorizzate e rimorchi.
- **Badge:** Log accessi tramite badge.
- **Match:** Algoritmo ottimizzato per incrociare i dati di pesata con le riprese delle telecamere.
- **Carica Dati:** Interfaccia web per caricare nuovi file di log.
