import 'package:material_ui/material_ui.dart';

import '../../../schedule/data/dose.dart';
import '../../data/extracted_prescription.dart';

/// Editable state of one medicine on the review screen. Owns its text
/// controllers; the screen disposes drafts it removes.
class MedicineDraft {
  MedicineDraft.fromExtracted(ExtractedMedicine source)
    : controllers = {
        for (final f in MedicineField.values)
          f: TextEditingController(text: source.fields[f]?.value ?? ''),
      },
      meal = source.meal,
      _flagged = {
        for (final f in MedicineField.values)
          if (source.needsReview(f)) f,
      } {
    _initial = {for (final e in controllers.entries) e.key: e.value.text};
  }

  /// A medicine the patient adds by hand: nothing is flagged.
  MedicineDraft.empty()
    : controllers = {
        for (final f in MedicineField.values) f: TextEditingController(),
      },
      _flagged = {} {
    _initial = {for (final f in MedicineField.values) f: ''};
  }

  final Map<MedicineField, TextEditingController> controllers;
  final Set<MedicineField> _flagged;
  late final Map<MedicineField, String> _initial;
  MealTiming? meal;

  /// Flagged by the reader and not yet changed by the patient.
  bool needsReview(MedicineField field) =>
      _flagged.contains(field) && controllers[field]!.text == _initial[field];

  ReviewedMedicine toReviewed() => ReviewedMedicine(
    values: {
      for (final e in controllers.entries)
        if (e.value.text.trim().isNotEmpty) e.key: e.value.text.trim(),
    },
    meal: meal,
  );

  void dispose() {
    for (final c in controllers.values) {
      c.dispose();
    }
  }
}
