import 'package:flutter/material.dart';

import '../../domain/letter_summary.dart';

class LetterListTile extends StatelessWidget {
  const LetterListTile({
    super.key,
    required this.letter,
    required this.onTap,
  });

  final LetterSummary letter;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final metadata = <String>[
      if ((letter.dateDisplay ?? '').isNotEmpty) letter.dateDisplay!,
      if ((letter.recipient ?? '').isNotEmpty) letter.recipient!,
      if ((letter.placeWritten ?? '').isNotEmpty) letter.placeWritten!,
    ];

    return ListTile(
      title: Text(letter.title),
      subtitle: metadata.isEmpty ? null : Text(metadata.join('  •  ')),
      trailing: const Icon(Icons.chevron_right),
      onTap: onTap,
    );
  }
}
