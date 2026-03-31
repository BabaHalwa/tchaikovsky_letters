# tchaikovsky_letters_app

Offline-first Flutter reader for the Tchaikovsky letters database bundled with the app.

## Bundled database

- The SQLite file lives at `db/tchaikovsky_letters.db`.
- It is packaged as a Flutter asset.
- On first launch, the app copies that bundled file into the app's local database directory.
- After that, the app opens the copied database with `sqflite` and reads from the local copy only.

This means normal app use is fully offline. There is no backend, sync service, or network dependency for reading letters.

## Running the app

```bash
flutter pub get
flutter run
```

The MVP currently supports:

- loading the bundled offline database
- listing letters from the `letters` table
- searching by title, recipient, or translation text
- sorting by oldest or newest
- opening a detail screen for a single letter
