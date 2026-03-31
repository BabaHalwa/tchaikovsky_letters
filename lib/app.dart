import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';

import 'core/db/database_bootstrap.dart';
import 'core/db/database_service.dart';
import 'features/letters/data/letter_repository.dart';
import 'features/letters/presentation/letters_list_page.dart';

class TchaikovskyLettersApp extends StatefulWidget {
  const TchaikovskyLettersApp({super.key});

  @override
  State<TchaikovskyLettersApp> createState() => _TchaikovskyLettersAppState();
}

class _TchaikovskyLettersAppState extends State<TchaikovskyLettersApp> {
  late final Future<LetterRepository> _repositoryFuture;

  @override
  void initState() {
    super.initState();
    _repositoryFuture = _initializeRepository();
  }

  Future<LetterRepository> _initializeRepository() async {
    _assertSupportedPlatform();
    final bootstrap = DatabaseBootstrap();
    final service = DatabaseService();
    final database = await bootstrap.ensureDatabaseCopied();
    await service.open(database.path);
    return LetterRepository(service);
  }

  void _assertSupportedPlatform() {
    if (kIsWeb) {
      throw UnsupportedError(
        'This offline MVP currently supports Android, iOS, and macOS. '
        'Web is not supported because the bundled SQLite database is copied to local app storage and opened with sqflite.',
      );
    }

    switch (defaultTargetPlatform) {
      case TargetPlatform.android:
      case TargetPlatform.iOS:
      case TargetPlatform.macOS:
        return;
      case TargetPlatform.fuchsia:
      case TargetPlatform.linux:
      case TargetPlatform.windows:
        throw UnsupportedError(
          'This offline MVP currently targets Android, iOS, and macOS only.',
        );
    }
  }

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Tchaikovsky Letters',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: const Color(0xFF71523A)),
        useMaterial3: true,
      ),
      home: FutureBuilder<LetterRepository>(
        future: _repositoryFuture,
        builder: (context, snapshot) {
          if (snapshot.connectionState != ConnectionState.done) {
            return const _AppLoadingScreen();
          }
          if (snapshot.hasError) {
            return _AppErrorScreen(error: snapshot.error);
          }
          final repository = snapshot.data!;
          return LettersListPage(repository: repository);
        },
      ),
    );
  }
}

class _AppLoadingScreen extends StatelessWidget {
  const _AppLoadingScreen();

  @override
  Widget build(BuildContext context) {
    return const Scaffold(
      body: Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            CircularProgressIndicator(),
            SizedBox(height: 16),
            Text('Loading offline letters database...'),
          ],
        ),
      ),
    );
  }
}

class _AppErrorScreen extends StatelessWidget {
  const _AppErrorScreen({required this.error});

  final Object? error;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const Icon(Icons.error_outline, size: 48),
              const SizedBox(height: 16),
              Text(
                'The offline database could not be opened.',
                style: Theme.of(context).textTheme.titleMedium,
                textAlign: TextAlign.center,
              ),
              const SizedBox(height: 8),
              Text(
                '$error',
                style: Theme.of(context).textTheme.bodySmall,
                textAlign: TextAlign.center,
              ),
            ],
          ),
        ),
      ),
    );
  }
}
