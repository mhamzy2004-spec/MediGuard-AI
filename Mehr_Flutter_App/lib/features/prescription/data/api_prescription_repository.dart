import 'dart:typed_data';

import '../../../core/network/api_client.dart';
import 'extracted_prescription.dart';
import 'prescription_repository.dart';

class ApiPrescriptionRepository implements PrescriptionRepository {
  ApiPrescriptionRepository(this._api, this._isCurrentSession);

  final ApiClient _api;
  final bool Function() _isCurrentSession;

  void _checkSession() {
    if (!_isCurrentSession()) {
      throw StateError('Your session has changed. Please sign in again.');
    }
  }

  @override
  Future<List<ExtractedMedicine>> extract(Uint8List photo) async {
    _checkSession();

    if (photo.isEmpty || photo.length > 10 * 1024 * 1024) {
      throw const FormatException('Select an image smaller than 10 MB.');
    }

    final isPng =
        photo.length >= 8 &&
        photo[0] == 137 &&
        photo[1] == 80 &&
        photo[2] == 78 &&
        photo[3] == 71 &&
        photo[4] == 13 &&
        photo[5] == 10 &&
        photo[6] == 26 &&
        photo[7] == 10;

    final isJpeg =
        photo.length >= 3 &&
        photo[0] == 255 &&
        photo[1] == 216 &&
        photo[2] == 255;

    if (!isPng && !isJpeg) {
      throw const FormatException('Only JPEG and PNG images are supported.');
    }

    final response = await _api.uploadImage(
      '/prescriptions/extract',
      bytes: photo,
      filename: isPng ? 'prescription.png' : 'prescription.jpg',
      contentType: isPng ? 'image/png' : 'image/jpeg',
    );

    _checkSession();

    if (response is! Map ||
        response['verified'] != false ||
        response['review_required'] != true) {
      throw const FormatException('Invalid prescription response.');
    }

    final status = response['status'];

    if (status == 'NO_TEXT' || status == 'NO_MEDICINE_ENTITIES') {
      return [];
    }

    if (status != 'REVIEW_REQUIRED') {
      throw const FormatException('Unexpected extraction status.');
    }

    final medicines = response['medicines'];

    if (medicines is! List ||
        medicines.isEmpty ||
        medicines.length != response['medicine_count']) {
      throw const FormatException('Invalid extracted medicines.');
    }

    return medicines.map<ExtractedMedicine>((item) {
      final data = Map<String, dynamic>.from(item as Map);

      if (data['review_required'] != true ||
          data['verification_status'] != 'pending') {
        throw const FormatException('Invalid medicine review status.');
      }

      final fields = <MedicineField, ExtractedField>{};

      void addField(MedicineField field, String key) {
        final value = data[key];

        if (value is String && value.trim().isNotEmpty) {
          // OCR confidence is line-level, not field-level.
          // Require review of every extracted field.
          fields[field] = ExtractedField(value.trim(), 0.0);
        }
      }

      addField(MedicineField.name, 'medicine_name');
      addField(MedicineField.strength, 'strength');
      addField(MedicineField.dose, 'dosage');
      addField(MedicineField.frequency, 'frequency');
      addField(MedicineField.duration, 'duration');
      addField(MedicineField.instructions, 'instructions');

      final rxnorm = data['rxnorm'];

      return ExtractedMedicine(
        fields: fields,
        matchStatus: data['match_status'] as String?,
        rxnormStatus: rxnorm is Map ? rxnorm['status'] as String? : null,
        rxcuis: rxnorm is Map && rxnorm['rxcui'] is List
            ? List<String>.from(rxnorm['rxcui'])
            : const [],
        lineConfidence: (data['ocr_confidence'] as num?)?.toDouble(),
      );
    }).toList();
  }

  @override
  Future<void> submit(List<ReviewedMedicine> medicines) async {
    _checkSession();

    if (medicines.isEmpty || medicines.length > 50) {
      throw const FormatException('Enter between 1 and 50 medicines.');
    }

    final profile = await _api.get('/profile/me');

    _checkSession();

    if (profile is! Map || profile['patient_id'] is! int) {
      throw StateError('Patient profile could not be found.');
    }

    final patientId = profile['patient_id'] as int;

    final items = medicines.map((medicine) {
      final values = medicine.values;

      final instructions = [
        if (values[MedicineField.instructions]?.isNotEmpty == true)
          values[MedicineField.instructions]!,
        if (values[MedicineField.timing]?.isNotEmpty == true)
          'Timing: ${values[MedicineField.timing]}',
        if (medicine.meal != null) 'Meal instruction: ${medicine.meal!.label}',
      ].join('\n');

      return <String, dynamic>{
        'extracted_medicine_name': values[MedicineField.name],
        'strength': values[MedicineField.strength],
        'dosage': values[MedicineField.dose],
        'frequency': values[MedicineField.frequency],
        'duration': values[MedicineField.duration],
        'instructions': instructions.isEmpty ? null : instructions,
      };
    }).toList();

    _checkSession();

    await _api.post(
      '/prescriptions/create',
      data: {'patient_id': patientId, 'items': items},
    );

    _checkSession();
  }
}
