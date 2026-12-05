class CaregiverDashboardSummary {
  const CaregiverDashboardSummary({
    required this.linkedPatients,
    required this.pendingRequests,
  });

  final int linkedPatients;
  final int pendingRequests;

  factory CaregiverDashboardSummary.fromJson(Map<String, dynamic> json) {
    return CaregiverDashboardSummary(
      linkedPatients: json['linked_patients'] as int,

      pendingRequests: json['pending_requests'] as int,
    );
  }
}
