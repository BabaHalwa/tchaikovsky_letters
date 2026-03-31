import 'package:sqflite/sqflite.dart';

class DatabaseService {
  Database? _database;

  Database get database {
    final value = _database;
    if (value == null) {
      throw StateError('Database has not been opened.');
    }
    return value;
  }

  Future<Database> open(String path) async {
    final existing = _database;
    if (existing != null && existing.path == path) {
      return existing;
    }
    final db = await openDatabase(path, readOnly: false);
    _database = db;
    return db;
  }
}
