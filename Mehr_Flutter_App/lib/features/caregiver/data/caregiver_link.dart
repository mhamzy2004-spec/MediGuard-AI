enum LinkStatus {
  pending,
  approved,
  rejected,
  revoked;

  static LinkStatus fromJson(String value) {
    return values.firstWhere((status) => status.name == value);
  }

  String get label {
    return switch (this) {
      LinkStatus.pending => 'Pending',
      LinkStatus.approved => 'Approved',
      LinkStatus.rejected => 'Rejected',
      LinkStatus.revoked => 'Revoked',
    };
  }
}

class CaregiverLink {
  const CaregiverLink({
    required this.id,
    required this.caregiverId,
    required this.patientId,
    required this.status,
    required this.isApproved,
    required this.createdAt,
    required this.updatedAt,
    this.caregiverName,
    this.patientName,
    this.relationshipType,
    this.respondedAt,
  });

  final int id;
  final int caregiverId;
  final int patientId;

  final String? caregiverName;
  final String? patientName;
  final String? relationshipType;

  final LinkStatus status;
  final bool isApproved;

  final DateTime createdAt;
  final DateTime updatedAt;
  final DateTime? respondedAt;

  bool get isPending => status == LinkStatus.pending;

  bool get isActive => status == LinkStatus.approved && isApproved;

  bool get canRevoke =>
      status == LinkStatus.pending || status == LinkStatus.approved;

  factory CaregiverLink.fromJson(Map<String, dynamic> json) {
    return CaregiverLink(
      id: json['id'] as int,

      caregiverId: json['caregiver_id'] as int,

      patientId: json['patient_id'] as int,

      caregiverName: json['caregiver_name'] as String?,

      patientName: json['patient_name'] as String?,

      relationshipType: json['relationship_type'] as String?,

      status: LinkStatus.fromJson(json['status'] as String),

      isApproved: json['is_approved'] as bool,

      createdAt: DateTime.parse(json['created_at'] as String),

      updatedAt: DateTime.parse(json['updated_at'] as String),

      respondedAt: json['responded_at'] == null
          ? null
          : DateTime.parse(json['responded_at'] as String),
    );
  }
}
