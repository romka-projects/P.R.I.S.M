# P.R.I.S.M.

**Personal Recorder & Information Study Manager**

Applicazione desktop in Python e **PySide6** progettata per pianificare, registrare e monitorare il percorso universitario: esami, CFU, piano di studi, task settimanali, calendario e statistiche di produttività, tutto salvato in locale su database **SQLite**.

---

## Funzionalità principali

- **Dashboard iniziale (Home)**
  - Tre grafici KPI a ciambella interattivi: **Percorso Esami**, **Task Oggi** e **Progresso CFU** (suddivisi per anno accademico, attività extra come Tesi/Tirocinio ed esami in previsione).
  - Pannello promemoria e panoramica giornaliera (*Today Dashboard*).
  - Accesso rapido ai 6 moduli principali dell'applicazione.
- **Gestione Esami**
  - Registrazione, modifica ed eliminazione delle date d'appello.
  - Tracciamento degli esami superati e sistema di **previsione** per simulare l'avanzamento di esami e CFU.
  - Menu contestuali rapidi su esami e singole date.
- **Task Tracker Settimanale**
  - Pianificazione giornaliera su vista settimanale con barre di filtro e grafici di andamento (giornaliero, complessivo e trend).
  - Supporto sia per task singole che per **task ricorrenti** con gestione delle eccezioni.
- **Piano di Studi**
  - Organizzazione degli insegnamenti per anno accademico (Triennale) con calcolo CFU e attività extra (*Tirocinio*, *Tesi*).
  - Azioni rapide da tasto destro per aggiungere appelli, segnare esami come superati o includerli nella previsione.
- **Generatore Automatico Piano Task**
  - Genera automaticamente una scaletta di task di preparazione in vista degli appelli futuri.
  - Configurabile per modalità (*Completo*, *Compatto*, *Intensivo*), orizzonte temporale (30/60/90 giorni o tutti gli esami futuri), carico massimo giornaliero, giorni esclusi e anteprima in tempo reale.
- **Calendario Appelli & Task**
  - Vista mensile unificata con gli appelli d'esame e le scadenze delle task.
- **Statistiche di Studio & Produttività**
  - Percentuale di completamento generale, giorno più produttivo, serie di giorni consecutivi (*streak*) e distribuzione delle materie più studiate.

---

## Requisiti

- **Python 3.10+**
- **PySide6**

---

## Installazione e avvio

1. **Clona la repository**

   ```bash
   git clone https://github.com/romka-projects/P.R.I.S.M.git
   cd P.R.I.S.M
   ```

2. **Installa la dipendenza**

   ```bash
   pip install PySide6
   ```

3. **Avvia l'applicazione**

   ```bash
   python main.py
   ```

   Su Windows puoi anche avviare l'app tramite lo script incluso:

   ```bat
   Avvia_PRISM.bat
   ```

> Al primo avvio viene creato automaticamente il database locale `esami.db` con lo schema e le migrazioni necessarie. I dati personali (database, backup e log) sono esclusi dal tracciamento Git tramite `.gitignore`.

---

## Struttura del progetto

```text
P.R.I.S.M/
├── main.py               # Entry point dell'applicazione
├── Avvia_PRISM.bat       # Launcher rapido per Windows
├── app/                  # Bootstrap, controller e coordinatori finestre/refresh
├── core/                 # Database SQLite, migrazioni, repository, modelli e servizi
├── ui/                   # Tema scuro, schermata Home, grafici KPI e componenti UI
├── windows/              # Finestre dedicate (Piano di Studi, Piano Task, Calendario, Statistiche)
├── task_tracker/         # Modulo Task Tracker settimanale (core + componenti UI)
└── tests/                # Suite di test automatici (architettura, core e UI PySide6)
```

---

## Test

La suite di test utilizza `unittest` (standard library Python):

```bash
python -m unittest discover -s tests -v
```
