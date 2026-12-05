import 'caregiver_link.dart';
import 'caregiver_dashboard_summary.dart';

abstract class CaregiverRepository {
  Future<CaregiverLink> sendRequest({
    required String patientEmail,
    required String relationshipType,
  });

  Future<List<CaregiverLink>> getSentRequests();

  Future<List<CaregiverLink>> getReceivedRequests();

  Future<CaregiverLink> approveRequest(int linkId);

  Future<CaregiverLink> rejectRequest(int linkId);

  Future<List<CaregiverLink>> getLinkedPatients();

  Future<List<CaregiverLink>> getLinkedCaregivers();

  Future<CaregiverLink> revokeLink(int linkId);

  Future<CaregiverDashboardSummary> getDashboardSummary();
}
