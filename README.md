# P.R.I.S.M.

**Personal Recorder & Information Study Manager**

Applicazione desktop in Python e **PySide6** per pianificare, registrare e monitorare il percorso universitario: esami, CFU, piano di studi, task settimanali, calendario, statistiche di produttività e gestione sicura dei dati locali su **SQLite**.

---

## Funzionalità principali

- **Dashboard iniziale (Home)**
  - Tre grafici KPI a ciambella interattivi: **Percorso Esami**, **Task Oggi** e **Progresso CFU** (suddivisi per anno accademico, attività extra *Tesi/Tirocinio* e previsioni, con hover sul progresso reale).
  - Pannello promemoria (*ReminderPanel*) e panoramica giornaliera (*TodayDashboard*).
  - Schede di accesso rapido ai 6 moduli principali.
- **Gestione Esami**
  - Registrazione, modifica rapida (anche via doppio clic con `DateEditDialog`) ed eliminazione di singoli appelli o intere materie.
  - Sistema di **previsione** per proiettare l'avanzamento di esami e CFU.
  - Menu contestuali rapidi su materie e singole date.
- **Task Tracker Settimanale**
  - Vista settimanale a colonne per giorno con filtri (ricerca titolo, materia, incomplete, scadute, ricorrenti) e grafici di andamento (ciambella giornaliera, barre settimanali e trend).
  - Supporto a task singole e **task ricorrenti** (giornaliere, settimanali, mensili) con gestione delle eccezioni.
- **Piano di Studi**
  - Insegnamenti organizzati per anno accademico (Triennale) con gestione CFU e attività extra (*Tirocinio*, *Tesi*).
- **Generatore Automatico Piano Task**
  - Generazione automatica delle task di preparazione verso gli appelli futuri con modalità (*Completo*, *Compatto*, *Intensivo*), orizzonte temporale, limite giornaliero, giorni esclusi e anteprima selezionabile.
- **Calendario Appelli & Task**
  - Vista mensile unificata degli appelli d'esame e delle scadenze delle task.
- **Statistiche di Studio & Produttività**
  - Completamento complessivo, giorno più produttivo, serie di giorni consecutivi (*streak*) e distribuzione per materia.
- **Sicurezza dati & UX**
  - Backup automatico giornaliero del database con rotazione in `backups/` + export/import rapido (`.db` e `.json`).
  - Persistenza automatica di dimensione, posizione e stato (massimizzata/normale) delle finestre tramite `QSettings`, con recupero automatico sullo schermo visibile in caso di cambio monitor o risoluzione.
  - Barra dei menu (`Dati` e `Navigazione`) con scorciatoie da tastiera globali.

---

## Struttura del progetto

```text
P.R.I.S.M/
├── main.py                        # Entry point dell'applicazione
├── Avvia_PRISM.bat                # Launcher rapido Windows (pythonw/pyw/python/py)
├── pyproject.toml                 # Configurazione pacchetto, dipendenze, pytest e ruff
├── .github/workflows/ci.yml       # Pipeline CI (ruff check + pytest offscreen)
├── app/
│   ├── exam_app.py                # Bootstrap e lifecycle dell'applicazione
│   ├── exam_controller.py         # Coordinamento UI esami -> ExamService -> refresh
│   ├── study_plan_controller.py   # Coordinamento azioni Piano di Studi e Piano Task
│   ├── data_controller.py         # Dialoghi backup rapido, export e import DB
│   ├── window_coordinator.py      # Apertura finestre e persistenza stato via QSettings
│   └── refresh_coordinator.py     # Sincronizzazione viste e rilevamento modifiche DB
├── core/
│   ├── database_manager.py        # Connessione SQLite, setup schema e facade backup
│   ├── database_backup.py         # Backup atomico SQLite, rotazione e export/import DB/JSON
│   ├── migrations.py              # Migrazioni versionate dello schema SQLite
│   ├── models.py                  # Modelli condivisi (ExamRecord, TaskRecord, TaskItem, ProgressSnapshot)
│   ├── exam_service.py            # Regole di business e validazione esami/previsioni
│   ├── progress_service.py        # Calcolo snapshot avanzamento esami, CFU e task
│   ├── task_statistics_service.py # Metriche di produttività e streak
│   ├── date_utils.py              # Parsing e formattazione date (GG-MM-AAAA)
│   ├── logging_config.py          # Configurazione logging su gestore_esami.log
│   └── repositories/              # Layer accesso dati per entità (base, exam, study_plan, settings, task)
├── ui/
│   ├── app_theme.py               # Palette scura, font e helper QSS centralizzati
│   ├── app_menus.py               # Menu contestuali, QMenuBar e scorciatoie globali
│   ├── components/                # Componenti riutilizzabili (DonutChart, ClickableCell, DateEditDialog, section_card)
│   ├── home_screen.py             # Dashboard Home (KPI, action cards, promemoria, oggi)
│   ├── exam_management_view.py    # Vista Gestione Esami
│   ├── exam_table.py              # Tabella interattiva degli appelli
│   ├── input_section.py           # Form inserimento/modifica esami
│   ├── progress_section.py        # Card riepilogo avanzamento esami e CFU
│   ├── home_action_card.py        # Card di navigazione Home
│   ├── reminder_panel.py          # Pannello promemoria e urgenze
│   ├── today_dashboard.py         # Riepilogo task giornaliere
│   └── window_utils.py            # Utilità posizionamento e validazione finestre
├── windows/
│   ├── study_plan_window.py       # Finestra Piano di Studi
│   ├── task_plan_window.py        # Orchestratore Generatore Piano Task
│   ├── task_plan_controls.py      # Pannello controlli configurazione Piano Task
│   ├── task_plan_preview.py       # Pannello anteprima e selezione esami
│   ├── task_plan_settings.py      # Persistenza e validazione impostazioni Piano Task
│   ├── calendar_window.py         # Finestra Calendario Appelli & Task
│   └── statistics_window.py       # Finestra Statistiche di Studio & Produttività
├── task_tracker/
│   ├── window.py                  # Finestra Task Tracker Settimanale
│   ├── core/                      # Adattatore dati settimanali/mensili, config e StudyPlanGenerator
│   └── ui/                        # Dashboard, colonne giornaliere, filtri, form e grafici
└── tests/
    ├── test_architecture.py       # Vincoli strutturali e separazione componenti
    ├── test_core.py               # Test servizi, repository, migrazioni, backup/export/import
    └── test_pyside6_ui.py         # Test UI PySide6 (offscreen), scorciatoie e persistenza finestre
```

---

## Requisiti

- **Python 3.10+**
- **PySide6**
- *(Sviluppo / test)* **pytest**, **ruff**

---

## Installazione e avvio

1. **Clona la repository**

   ```bash
   git clone https://github.com/romka-projects/P.R.I.S.M.git
   cd P.R.I.S.M
   ```

2. **Installa le dipendenze**

   Installazione in modalità sviluppo con strumenti di test e lint (`pytest`, `ruff`):

   ```bash
   pip install -e ".[dev]"
   ```

   Oppure solo la dipendenza runtime:

   ```bash
   pip install PySide6
   ```

3. **Avvia l'applicazione**

   ```bash
   python main.py
   ```

   Su Windows puoi avviare l'app direttamente senza finestra di terminale tramite lo script incluso:

   ```bat
   Avvia_PRISM.bat
   ```

   Lo script rileva automaticamente `pythonw`, `pyw`, `python` o `py` nel `PATH`.

---

## Scorciatoie da tastiera

Tutte le scorciatoie sono visibili nella barra dei menu (**Dati** e **Navigazione**) e attive a livello di applicazione:

| Scorciatoia | Azione |
|---|---|
| `Ctrl+B` | Backup rapido del database in `backups/` |
| `Ctrl+E` | Esporta database (`.db` o `.json`) |
| `Ctrl+I` | Importa backup (`.db` o `.json`, con conferma) |
| `F5` | Aggiorna manualmente viste e dati |
| `Ctrl+N` | Nuovo esame / apre **Gestione Esami** con focus sulla materia |
| `Ctrl+T` | Nuova task / apre **Task Tracker Settimanale** |
| `Ctrl+P` | Apre **Piano di Studi** |
| `Ctrl+Shift+P` | Apre **Generatore Piano Task** |
| `Ctrl+K` | Apre **Calendario Appelli & Task** |
| `Ctrl+Shift+S` | Apre **Statistiche di Studio & Produttività** |

---

## Backup locale, export e import del database

- **Database locale**: al primo avvio viene creato automaticamente `esami.db` nella cartella del progetto con migrazioni versionate (`MigrationManager`).
- **Backup automatico giornaliero**: all'avvio dell'applicazione (`ExamApp.run()`), `DatabaseBackupManager.create_daily_backup()` salva al massimo una copia giornaliera nella cartella `backups/` con formato `esami_YYYY-MM-DD_HH-MM-SS.db`, usando l'API transazionale `sqlite3.Connection.backup()` su file temporaneo + sostituzione atomica.
- **Rotazione automatica**: vengono mantenuti automaticamente solo gli ultimi **10 backup** più recenti, eliminando quelli più vecchi.
- **Backup manuale, export e import**: accessibili dal menu **Dati** (`Ctrl+B`, `Ctrl+E`, `Ctrl+I`). L'export supporta sia copie SQLite `.db` sia file `.json` leggibili; l'import valida preventivamente il file selezionato, chiede conferma all'utente e crea sempre un backup di sicurezza prima di sostituire i dati correnti.
- **Esclusione da Git**: `esami.db`, `*.db*`, `backups/`, `*.log` e le cache locali sono esclusi tramite [.gitignore](.gitignore).

---

## Test e controllo qualità

Esegui l'intera suite di test (inclusi i test UI PySide6 in modalità headless):

```powershell
# Windows (PowerShell)
$env:QT_QPA_PLATFORM="offscreen"
pytest -v
```

```bash
# Linux / macOS
QT_QPA_PLATFORM=offscreen pytest -v
```

Controllo lint e stile con Ruff (se installato nell'ambiente):

```bash
ruff check .
```
