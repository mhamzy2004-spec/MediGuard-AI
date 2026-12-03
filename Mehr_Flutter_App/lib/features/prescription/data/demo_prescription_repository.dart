import 'dart:typed_data';

import '../../schedule/data/dose.dart';
import 'extracted_prescription.dart';
import 'prescription_repository.dart';

/// Returns the same sample reading for any photo (D-023). Some values are
/// deliberately missing or low-confidence so the review flags are visible.
class DemoPrescriptionRepository implements PrescriptionRepository {
  final submitted = <List<ReviewedMedicine>>[];

  @override
  Future<List<ExtractedMedicine>> extract(Uint8List photo) async {
    await Future<void>.delayed(const Duration(milliseconds: 900));
    return const [
      ExtractedMedicine(
        meal: MealTiming.afterMeal,
        fields: {
          MedicineField.name: ExtractedField('Glucophage', 0.97),
          MedicineField.strength: ExtractedField('500 mg', 0.95),
          MedicineField.dose: ExtractedField('1 tablet', 0.9),
          MedicineField.frequency: ExtractedField('Twice a day', 0.92),
          MedicineField.timing: ExtractedField('Morning and night', 0.7),
        },
      ),
      ExtractedMedicine(
        fields: {
          MedicineField.name: ExtractedField('Concor', 0.62),
          MedicineField.strength: ExtractedField('5 mg', 0.88),
          MedicineField.dose: ExtractedField('1 tablet', 0.9),
          MedicineField.frequency: ExtractedField('Once a day', 0.9),
          MedicineField.timing: ExtractedField('Morning', 0.85),
          MedicineField.duration: ExtractedField('30 days', 0.58),
        },
      ),
    ];
  }

  @override
  Future<void> submit(List<ReviewedMedicine> medicines) async {
    await Future<void>.delayed(const Duration(milliseconds: 600));
    submitted.add(medicines);
  }
}
