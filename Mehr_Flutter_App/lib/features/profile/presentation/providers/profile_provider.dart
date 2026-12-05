import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/config/demo_mode.dart';
import '../../../../core/network/api_client.dart';

import '../../../auth/presentation/providers/session_provider.dart';

import '../../data/profile.dart';
import '../../data/profile_repository.dart';
import '../../data/api_profile_repository.dart';

// Profile repository provider.
final profileRepositoryProvider = Provider<ProfileRepository>((ref) {
  return ApiProfileRepository(ref.watch(apiClientProvider));
});

// Profile state management.
class ProfileNotifier extends AsyncNotifier<Profile?> {
  ProfileRepository get _repo => ref.read(profileRepositoryProvider);

  @override
  Future<Profile?> build() async {
    final demoMode = ref.watch(demoModeProvider);

    final userId = ref.watch(
      sessionProvider.select((session) => session.value?.id),
    );

    final repository = ref.watch(profileRepositoryProvider);

    // No backend request in demo mode or
    // when the user is logged out.
    if (demoMode || userId == null) {
      return null;
    }

    final profile = await repository.getProfile();

    if (profile.id != userId) {
      throw StateError('Profile does not match the current account.');
    }

    return profile;
  }

  // Refresh profile from the backend.
  Future<void> refreshProfile() async {
    ref.invalidateSelf();
    await future;
  }

  // Update profile information.
  Future<void> updateProfile(Map<String, dynamic> updates) async {
    final session = ref.read(sessionProvider).value;

    if (session == null || ref.read(demoModeProvider)) {
      throw StateError('An active backend session is required.');
    }

    final updatedProfile = await _repo.updateProfile(updates);

    final currentUser = ref.read(sessionProvider).value;

    // Prevent updating another user's session.
    if (currentUser == null ||
        currentUser.id != session.id ||
        updatedProfile.id != session.id) {
      throw StateError('The authenticated account has changed.');
    }

    // Update the profile using the backend response.
    state = AsyncData(updatedProfile);

    // Synchronize the authenticated user's name.
    ref
        .read(sessionProvider.notifier)
        .updateUserProfile(
          userId: updatedProfile.id,
          fullName: updatedProfile.fullName,
        );
  }

  // Change the user's password.
  Future<void> changePassword({
    required String currentPassword,
    required String newPassword,
  }) async {
    final session = ref.read(sessionProvider).value;

    if (session == null || ref.read(demoModeProvider)) {
      throw StateError('An active backend session is required.');
    }

    await _repo.changePassword(
      currentPassword: currentPassword,
      newPassword: newPassword,
    );
  }
}

// Global profile provider.
final profileProvider = AsyncNotifierProvider<ProfileNotifier, Profile?>(
  ProfileNotifier.new,
);
