import 'package:flutter/foundation.dart';

import '../../schedule/data/dose.dart';

/// Editable details of one prescribed medicine.
enum MedicineField {
  name('Medicine name', 'e.g. Glucophage', missing: 'Enter the medicine name'),
  strength('Strength', 'e.g. 500 mg'),
  dose('Dose', 'e.g. 1 tablet', missing: 'Enter the dose, e.g. 1 tablet'),
  frequency(
    'How often',
    'e.g. Twice a day',
    missing: 'Enter how often to take it',
  ),
  duration('How long', 'e.g. 30 days', missing: 'Enter how long to take it'),
  timing('When to take it', 'e.g. 8:00 AM and 8:00 PM'),
  instructions('Special instructions', 'Anything else the doctor wrote');

  const MedicineField(this.label, this.hint, {this.missing});

  final String label;
  final String hint;
  final String? missing;

  bool get required => missing != null;
}

/// A value extracted from the prescription photo.
@immutable
class ExtractedField {
  const ExtractedField(this.value, this.confidence);

  final String? value;
  final double confidence;
}

/// Medicine extracted through the prescription OCR and NER pipeline.
@immutable
class ExtractedMedicine {
  const ExtractedMedicine({
    required this.fields,
    this.meal,
    this.matchStatus,
    this.rxnormStatus,
    this.rxcuis = const [],
    this.lineConfidence,
  });

  final Map<MedicineField, ExtractedField> fields;

  final MealTiming? meal;

  // Local medicine dictionary matching status.
  final String? matchStatus;

  // RxNorm reference information.
  final String? rxnormStatus;
  final List<String> rxcuis;

  // OCR confidence for the original text line.
  final double? lineConfidence;

  static const reviewThreshold = 0.8;

  bool needsReview(MedicineField field) {
    final extracted = fields[field];

    if (extracted?.value == null) {
      return field.required;
    }

    return extracted!.confidence < reviewThreshold;
  }
}

/// Medicine after the patient has reviewed and corrected its details.
/// Patient review does not establish clinical verification.
@immutable
class ReviewedMedicine {
  const ReviewedMedicine({required this.values, this.meal});

  final Map<MedicineField, String> values;
  final MealTiming? meal;
}
