import 'package:flutter/foundation.dart';

import '../../schedule/data/dose.dart';

/// Editable details of one prescribed medicine (doc/UI_DESIGN_SPEC.md §8).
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

  /// Error shown when a required value is empty. Required fields are needed
  /// before a medicine can be scheduled and are never guessed.
  final String? missing;

  bool get required => missing != null;
}

/// A value read from the photo, with the reader's confidence (0–1).
@immutable
class ExtractedField {
  const ExtractedField(this.value, this.confidence);

  final String? value;
  final double confidence;
}

@immutable
class ExtractedMedicine {
  const ExtractedMedicine({required this.fields, this.meal});

  final Map<MedicineField, ExtractedField> fields;
  final MealTiming? meal;

  /// Below this confidence a value is flagged for the patient to check.
  static const reviewThreshold = 0.8;

  bool needsReview(MedicineField field) {
    final extracted = fields[field];
    if (extracted?.value == null) return field.required;
    return extracted!.confidence < reviewThreshold;
  }
}

/// A medicine after the patient has checked and corrected it.
@immutable
class ReviewedMedicine {
  const ReviewedMedicine({required this.values, this.meal});

  final Map<MedicineField, String> values;
  final MealTiming? meal;
}
