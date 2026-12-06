class RecognizedMedicine {
  const RecognizedMedicine({
    required this.drugId,
    required this.medicineName,
    this.genericName,
    this.brandName,
    this.activeIngredient,
    this.strength,
    this.dosageForm,
    this.manufacturer,
    this.proposedRxcui,
    this.verificationStatus,
  });

  final String drugId;
  final String medicineName;
  final String? genericName;
  final String? brandName;
  final String? activeIngredient;
  final String? strength;
  final String? dosageForm;
  final String? manufacturer;
  final String? proposedRxcui;
  final String? verificationStatus;

  factory RecognizedMedicine.fromJson(Map<String, dynamic> json) {
    return RecognizedMedicine(
      drugId: json['drug_id'] as String,
      medicineName: json['medicine_name'] as String,
      genericName: json['generic_name'] as String?,
      brandName: json['brand_name'] as String?,
      activeIngredient: json['active_ingredient'] as String?,
      strength: json['strength'] as String?,
      dosageForm: json['dosage_form'] as String?,
      manufacturer: json['manufacturer'] as String?,
      proposedRxcui: json['proposed_rxcui'] as String?,
      verificationStatus: json['verification_status'] as String?,
    );
  }
}

class RecognitionResult {
  const RecognitionResult({
    required this.status,
    required this.medicineId,
    required this.accepted,
    required this.verified,
    required this.confirmationRequired,
    required this.reasons,
    required this.modelVersion,
    required this.message,
    this.medicine,
    this.rxnorm,
  });

  final String status;
  final String? medicineId;
  final bool accepted;
  final bool verified;
  final bool confirmationRequired;
  final List<String> reasons;
  final String modelVersion;
  final String message;
  final RecognizedMedicine? medicine;
  final Map<String, dynamic>? rxnorm;

  bool get hasCandidate =>
      status == 'CANDIDATE_IDENTIFIED' &&
      medicine != null &&
      medicineId == medicine!.drugId &&
      !accepted &&
      !verified &&
      confirmationRequired;

  bool get isUncertain => status == 'UNCERTAIN';

  bool get isUnknown => status == 'UNKNOWN_OR_UNSUPPORTED';

  factory RecognitionResult.fromJson(Map<String, dynamic> json) {
    final medicineJson = json['medicine'];
    final rxnormJson = json['rxnorm'];

    final result = RecognitionResult(
      status: json['status'] as String,
      medicineId: json['medicine_id'] as String?,
      accepted: json['accepted'] as bool,
      verified: json['verified'] as bool,
      confirmationRequired: json['confirmation_required'] as bool,
      reasons: List<String>.from(json['reasons'] as List),
      modelVersion: json['model_version'] as String,
      message: json['message'] as String,
      medicine: medicineJson is Map
          ? RecognizedMedicine.fromJson(Map<String, dynamic>.from(medicineJson))
          : null,
      rxnorm: rxnormJson is Map ? Map<String, dynamic>.from(rxnormJson) : null,
    );

    if (result.accepted || result.verified || !result.confirmationRequired) {
      throw const FormatException('Unsafe recognition response');
    }

    if (!result.hasCandidate && !result.isUncertain && !result.isUnknown) {
      throw const FormatException('Invalid recognition result');
    }

    if (!result.hasCandidate &&
        (result.medicine != null || result.medicineId != null)) {
      throw const FormatException('Unexpected medicine candidate');
    }

    return result;
  }
}
