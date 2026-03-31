import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:tchaikovsky_letters_app/features/letters/domain/letter_summary.dart';
import 'package:tchaikovsky_letters_app/features/letters/presentation/widgets/letter_list_tile.dart';

void main() {
  testWidgets('letter list tile shows title and metadata', (tester) async {
    const letter = LetterSummary(
      id: 1,
      sourceLetterNo: '1',
      title: 'Letter 1',
      dateDisplay: 'summer 1848',
      year: 1848,
      recipient: 'Yelizaveta Schobert',
      placeWritten: 'Votkinsk',
    );

    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: LetterListTile(
            letter: letter,
            onTap: () {},
          ),
        ),
      ),
    );

    expect(find.text('Letter 1'), findsOneWidget);
    expect(find.textContaining('summer 1848'), findsOneWidget);
    expect(find.textContaining('Yelizaveta Schobert'), findsOneWidget);
  });
}
