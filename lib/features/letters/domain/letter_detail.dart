class LetterDetail {
  const LetterDetail({
    required this.id,
    required this.sourceLetterNo,
    required this.title,
    required this.dateDisplay,
    required this.year,
    required this.recipient,
    required this.placeWritten,
    required this.translationText,
    required this.notes,
    required this.sourceUrl,
  });

  final int id;
  final String? sourceLetterNo;
  final String title;
  final String? dateDisplay;
  final int? year;
  final String? recipient;
  final String? placeWritten;
  final String? translationText;
  final String? notes;
  final String? sourceUrl;

  factory LetterDetail.fromMap(Map<String, Object?> map) {
    return LetterDetail(
      id: (map['id'] as int?) ?? 0,
      sourceLetterNo: map['source_letter_no'] as String?,
      title: (map['title'] as String?)?.trim().isNotEmpty == true
          ? (map['title'] as String).trim()
          : 'Untitled letter',
      dateDisplay: (map['date_display'] as String?)?.trim(),
      year: map['year'] as int?,
      recipient: (map['recipient_normalized'] as String?)?.trim(),
      placeWritten: (map['place_written_normalized'] as String?)?.trim(),
      translationText: (map['translation_text'] as String?)?.trim(),
      notes: (map['notes'] as String?)?.trim(),
      sourceUrl: (map['source_url'] as String?)?.trim(),
    );
  }
}
