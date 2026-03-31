import 'package:sqflite/sqflite.dart';

import '../../../core/db/database_service.dart';
import '../domain/letter_detail.dart';
import '../domain/letter_summary.dart';

class LetterRepository {
  LetterRepository(this._databaseService);

  final DatabaseService _databaseService;

  Database get _database => _databaseService.database;

  Future<List<LetterSummary>> fetchLetters({
    String? query,
    String sort = 'asc',
    int limit = 100,
    int offset = 0,
  }) async {
    final normalizedSort = sort.toLowerCase() == 'desc' ? 'DESC' : 'ASC';
    final trimmedQuery = query?.trim();
    final sql = StringBuffer()
      ..writeln('SELECT')
      ..writeln('  id,')
      ..writeln('  source_letter_no,')
      ..writeln('  title,')
      ..writeln('  date_display,')
      ..writeln('  year,')
      ..writeln('  recipient_normalized,')
      ..writeln('  place_written_normalized')
      ..writeln('FROM letters');
    final arguments = <Object?>[];

    if (trimmedQuery != null && trimmedQuery.isNotEmpty) {
      sql
        ..writeln('WHERE')
        ..writeln('  LOWER(COALESCE(title, \'\')) LIKE ?')
        ..writeln('  OR LOWER(COALESCE(recipient_normalized, \'\')) LIKE ?')
        ..writeln('  OR LOWER(COALESCE(translation_text, \'\')) LIKE ?');
      final pattern = '%${trimmedQuery.toLowerCase()}%';
      arguments.addAll([pattern, pattern, pattern]);
    }

    sql
      ..writeln('ORDER BY')
      ..writeln('  CASE WHEN date_sort_start IS NULL OR date_sort_start = \'\' THEN 1 ELSE 0 END ASC,')
      ..writeln('  date_sort_start $normalizedSort,')
      ..writeln('  id ASC')
      ..writeln('LIMIT ? OFFSET ?');
    arguments.addAll([limit, offset]);

    final rows = await _database.rawQuery(sql.toString(), arguments);
    return rows.map(LetterSummary.fromMap).toList(growable: false);
  }

  Future<LetterDetail?> fetchLetterById(int id) async {
    final rows = await _database.query(
      'letters',
      columns: const [
        'id',
        'source_letter_no',
        'title',
        'date_display',
        'year',
        'recipient_normalized',
        'place_written_normalized',
        'translation_text',
        'notes',
        'source_url',
      ],
      where: 'id = ?',
      whereArgs: [id],
      limit: 1,
    );

    if (rows.isEmpty) {
      return null;
    }
    return LetterDetail.fromMap(rows.first);
  }
}
