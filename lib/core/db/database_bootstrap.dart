import 'dart:io';

import 'package:flutter/services.dart';
import 'package:path/path.dart' as p;
import 'package:path_provider/path_provider.dart';
import 'package:sqflite/sqflite.dart';

class DatabaseBootstrap {
  static const String assetPath = 'db/tchaikovsky_letters.db';
  static const String fileName = 'tchaikovsky_letters.db';

  Future<File> ensureDatabaseCopied() async {
    final databaseFile = await _databaseFile();
    if (await databaseFile.exists()) {
      return databaseFile;
    }

    await databaseFile.parent.create(recursive: true);
    final data = await rootBundle.load(assetPath);
    final bytes = data.buffer.asUint8List(data.offsetInBytes, data.lengthInBytes);
    await databaseFile.writeAsBytes(bytes, flush: true);
    return databaseFile;
  }

  Future<File> _databaseFile() async {
    final baseDatabasesPath = await getDatabasesPath();
    final supportDirectory = await getApplicationSupportDirectory();
    final targetDirectory = baseDatabasesPath.isNotEmpty
        ? baseDatabasesPath
        : p.join(supportDirectory.path, 'databases');
    return File(p.join(targetDirectory, fileName));
  }
}
