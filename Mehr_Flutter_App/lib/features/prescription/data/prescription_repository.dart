import 'dart:typed_data';

import 'extracted_prescription.dart';

/// Reading a prescription photo and saving the reviewed result.
///
/// Only a demo implementation exists: there is no OCR endpoint (G-05), and
/// saving needs the user's patient id (G-01).
abstract interface class PrescriptionRepository {
  Future<List<ExtractedMedicine>> extract(Uint8List photo);

  Future<void> submit(List<ReviewedMedicine> medicines);
}
