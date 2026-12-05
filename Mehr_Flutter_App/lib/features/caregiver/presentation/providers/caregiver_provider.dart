import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/network/api_client.dart';
import '../../../../core/config/demo_mode.dart';

import '../../../auth/data/user.dart';
import '../../../auth/presentation/providers/session_provider.dart';

import '../../data/caregiver_link.dart';
import '../../data/caregiver_dashboard_summary.dart';
import '../../data/caregiver_repository.dart';
import '../../data/api_caregiver_repository.dart';

// ==========================================
// Repository provider
// ==========================================

final caregiverRepositoryProvider = Provider<CaregiverRepository>((ref) {
  return ApiCaregiverRepository(ref.watch(apiClientProvider));
});

// ==========================================
// Active account provider
// ==========================================

final caregiverSessionProvider = Provider<User?>((ref) {
  final demoMode = ref.watch(demoModeProvider);
  final session = ref.watch(sessionProvider);

  if (demoMode || session.isLoading || session.hasError) {
    return null;
  }

  return session.value;
});

// ==========================================
// Caregiver: sent requests
// ==========================================

final sentRequestsProvider = FutureProvider.autoDispose<List<CaregiverLink>>((
  ref,
) async {
  final user = ref.watch(caregiverSessionProvider);

  if (user == null || user.role != UserRole.caregiver) {
    return [];
  }

  final repository = ref.watch(caregiverRepositoryProvider);

  return repository.getSentRequests();
});

// ==========================================
// Patient: received requests
// ==========================================

final receivedRequestsProvider =
    FutureProvider.autoDispose<List<CaregiverLink>>((ref) async {
      final user = ref.watch(caregiverSessionProvider);

      if (user == null || user.role != UserRole.patient) {
        return [];
      }

      final repository = ref.watch(caregiverRepositoryProvider);

      return repository.getReceivedRequests();
    });

// ==========================================
// Caregiver: linked patients
// ==========================================

final linkedPatientsProvider = FutureProvider.autoDispose<List<CaregiverLink>>((
  ref,
) async {
  final user = ref.watch(caregiverSessionProvider);

  if (user == null || user.role != UserRole.caregiver) {
    return [];
  }

  final repository = ref.watch(caregiverRepositoryProvider);

  return repository.getLinkedPatients();
});

// ==========================================
// Patient: linked caregivers
// ==========================================

final linkedCaregiversProvider =
    FutureProvider.autoDispose<List<CaregiverLink>>((ref) async {
      final user = ref.watch(caregiverSessionProvider);

      if (user == null || user.role != UserRole.patient) {
        return [];
      }

      final repository = ref.watch(caregiverRepositoryProvider);

      return repository.getLinkedCaregivers();
    });

// ==========================================
// Caregiver dashboard statistics
// ==========================================

final caregiverDashboardSummaryProvider =
    FutureProvider.autoDispose<CaregiverDashboardSummary?>((ref) async {
      final user = ref.watch(caregiverSessionProvider);

      if (user == null || user.role != UserRole.caregiver) {
        return null;
      }

      final repository = ref.watch(caregiverRepositoryProvider);

      return repository.getDashboardSummary();
    });

// ==========================================
// Linking actions controller
// ==========================================

class CaregiverActions {
  CaregiverActions({
    required this.repository,
    required this.currentUser,
    required this.refresh,
  });

  final CaregiverRepository repository;
  final User? Function() currentUser;
  final void Function() refresh;

  // Validate active account and role

  User _requireUser({UserRole? requiredRole}) {
    final user = currentUser();

    if (user == null) {
      throw StateError('An active backend session is required.');
    }

    if (user.role != UserRole.patient && user.role != UserRole.caregiver) {
      throw StateError('You are not authorized for this action.');
    }

    if (requiredRole != null && user.role != requiredRole) {
      throw StateError('You are not authorized for this action.');
    }

    return user;
  }

  // Verify account has not changed

  void _verifySession(User originalUser) {
    final user = currentUser();

    if (user == null ||
        user.id != originalUser.id ||
        user.role != originalUser.role) {
      throw StateError('The authenticated account has changed.');
    }
  }

  // Send linking request

  Future<CaregiverLink> sendRequest({
    required String patientEmail,
    required String relationshipType,
  }) async {
    final user = _requireUser(requiredRole: UserRole.caregiver);

    final result = await repository.sendRequest(
      patientEmail: patientEmail,
      relationshipType: relationshipType,
    );

    _verifySession(user);

    refresh();

    return result;
  }

  // Approve linking request

  Future<CaregiverLink> approveRequest(int linkId) async {
    final user = _requireUser(requiredRole: UserRole.patient);

    final result = await repository.approveRequest(linkId);

    _verifySession(user);

    refresh();

    return result;
  }

  // Reject linking request

  Future<CaregiverLink> rejectRequest(int linkId) async {
    final user = _requireUser(requiredRole: UserRole.patient);

    final result = await repository.rejectRequest(linkId);

    _verifySession(user);

    refresh();

    return result;
  }

  // Revoke link or cancel request

  Future<CaregiverLink> revokeLink(int linkId) async {
    final user = _requireUser();

    final result = await repository.revokeLink(linkId);

    _verifySession(user);

    refresh();

    return result;
  }
}

// ==========================================
// Actions provider
// ==========================================

final caregiverActionsProvider = Provider<CaregiverActions>((ref) {
  return CaregiverActions(
    repository: ref.watch(caregiverRepositoryProvider),

    currentUser: () => ref.read(caregiverSessionProvider),

    refresh: () {
      ref.invalidate(sentRequestsProvider);
      ref.invalidate(receivedRequestsProvider);
      ref.invalidate(linkedPatientsProvider);
      ref.invalidate(linkedCaregiversProvider);
      ref.invalidate(caregiverDashboardSummaryProvider);
    },
  );
});
