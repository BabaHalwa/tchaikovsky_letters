import 'package:flutter/material.dart';

import '../data/letter_repository.dart';
import '../domain/letter_detail.dart';

class LetterDetailPage extends StatefulWidget {
  const LetterDetailPage({
    super.key,
    required this.letterId,
    required this.repository,
  });

  final int letterId;
  final LetterRepository repository;

  @override
  State<LetterDetailPage> createState() => _LetterDetailPageState();
}

class _LetterDetailPageState extends State<LetterDetailPage> {
  late final Future<LetterDetail?> _letterFuture;

  @override
  void initState() {
    super.initState();
    _letterFuture = widget.repository.fetchLetterById(widget.letterId);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(),
      body: FutureBuilder<LetterDetail?>(
        future: _letterFuture,
        builder: (context, snapshot) {
          if (snapshot.connectionState != ConnectionState.done) {
            return const Center(child: CircularProgressIndicator());
          }
          if (snapshot.hasError) {
            return Center(
              child: Padding(
                padding: const EdgeInsets.all(24),
                child: Text(
                  'Could not load this letter.\n\n${snapshot.error}',
                  textAlign: TextAlign.center,
                ),
              ),
            );
          }
          final letter = snapshot.data;
          if (letter == null) {
            return const Center(child: Text('Letter not found.'));
          }
          return _LetterDetailView(letter: letter);
        },
      ),
    );
  }
}

class _LetterDetailView extends StatelessWidget {
  const _LetterDetailView({required this.letter});

  final LetterDetail letter;

  @override
  Widget build(BuildContext context) {
    return ListView(
      padding: const EdgeInsets.all(20),
      children: [
        Text(letter.title, style: Theme.of(context).textTheme.headlineSmall),
        if ((letter.sourceLetterNo ?? '').isNotEmpty) ...[
          const SizedBox(height: 8),
          Text('Letter ${letter.sourceLetterNo}', style: Theme.of(context).textTheme.labelLarge),
        ],
        const SizedBox(height: 20),
        _MetadataCard(letter: letter),
        const SizedBox(height: 20),
        Text('Translation', style: Theme.of(context).textTheme.titleMedium),
        const SizedBox(height: 8),
        SelectableText(
          (letter.translationText ?? '').isNotEmpty
              ? letter.translationText!
              : 'No translation text is available in this offline copy.',
          style: Theme.of(context).textTheme.bodyLarge?.copyWith(height: 1.5),
        ),
        if ((letter.notes ?? '').isNotEmpty) ...[
          const SizedBox(height: 24),
          Text('Notes', style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          SelectableText(letter.notes!, style: Theme.of(context).textTheme.bodyMedium?.copyWith(height: 1.5)),
        ],
        if ((letter.sourceUrl ?? '').isNotEmpty) ...[
          const SizedBox(height: 24),
          Text('Source URL', style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          SelectableText(letter.sourceUrl!, style: Theme.of(context).textTheme.bodySmall),
        ],
      ],
    );
  }
}

class _MetadataCard extends StatelessWidget {
  const _MetadataCard({required this.letter});

  final LetterDetail letter;

  @override
  Widget build(BuildContext context) {
    final rows = <({String label, String value})>[
      if ((letter.dateDisplay ?? '').isNotEmpty) (label: 'Date', value: letter.dateDisplay!),
      if ((letter.recipient ?? '').isNotEmpty) (label: 'Recipient', value: letter.recipient!),
      if ((letter.placeWritten ?? '').isNotEmpty) (label: 'Place', value: letter.placeWritten!),
      if (letter.year != null) (label: 'Year', value: '${letter.year}'),
    ];

    if (rows.isEmpty) {
      return const SizedBox.shrink();
    }

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          children: [
            for (final row in rows)
              Padding(
                padding: const EdgeInsets.only(bottom: 12),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    SizedBox(
                      width: 88,
                      child: Text(row.label, style: Theme.of(context).textTheme.labelLarge),
                    ),
                    Expanded(child: Text(row.value)),
                  ],
                ),
              ),
          ],
        ),
      ),
    );
  }
}
