import '../../../core/network/api_client.dart';

import 'caregiver_link.dart';
import 'caregiver_dashboard_summary.dart';
import 'caregiver_repository.dart';

class ApiCaregiverRepository implements CaregiverRepository {
  ApiCaregiverRepository(this._api);

  final ApiClient _api;

  static const _basePath = '/caregiver-links';

  CaregiverLink _parseLink(dynamic response) {
    return CaregiverLink.fromJson(Map<String, dynamic>.from(response as Map));
  }

  List<CaregiverLink> _parseLinks(dynamic response) {
    return (response as List)
        .map((item) => _parseLink(item))
        .toList(growable: false);
  }

  // 1. Send linking request

  @override
  Future<CaregiverLink> sendRequest({
    required String patientEmail,
    required String relationshipType,
  }) async {
    final response = await _api.post(
      '$_basePath/request',
      data: {
        'patient_email': patientEmail.trim().toLowerCase(),

        'relationship_type': relationshipType.trim(),
      },
    );

    return _parseLink(response);
  }

  // 2. Retrieve sent requests

  @override
  Future<List<CaregiverLink>> getSentRequests() async {
    final response = await _api.get('$_basePath/sent');

    return _parseLinks(response);
  }

  // 3. Retrieve received requests

  @override
  Future<List<CaregiverLink>> getReceivedRequests() async {
    final response = await _api.get('$_basePath/received');

    return _parseLinks(response);
  }

  // 4. Approve linking request

  @override
  Future<CaregiverLink> approveRequest(int linkId) async {
    final response = await _api.patch('$_basePath/$linkId/approve');

    return _parseLink(response);
  }

  // 5. Reject linking request

  @override
  Future<CaregiverLink> rejectRequest(int linkId) async {
    final response = await _api.patch('$_basePath/$linkId/reject');

    return _parseLink(response);
  }

  // 6. Retrieve linked Patients

  @override
  Future<List<CaregiverLink>> getLinkedPatients() async {
    final response = await _api.get('$_basePath/patients');

    return _parseLinks(response);
  }

  // 7. Retrieve linked Caregivers

  @override
  Future<List<CaregiverLink>> getLinkedCaregivers() async {
    final response = await _api.get('$_basePath/caregivers');

    return _parseLinks(response);
  }

  // 8. Revoke link or cancel request

  @override
  Future<CaregiverLink> revokeLink(int linkId) async {
    final response = await _api.delete('$_basePath/$linkId');

    return _parseLink(response);
  }

  // 9. Retrieve dashboard statistics

  @override
  Future<CaregiverDashboardSummary> getDashboardSummary() async {
    final response = await _api.get('$_basePath/dashboard-summary');

    return CaregiverDashboardSummary.fromJson(
      Map<String, dynamic>.from(response as Map),
    );
  }
}
