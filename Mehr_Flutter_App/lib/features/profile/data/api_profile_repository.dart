import '../../../core/network/api_client.dart';

import 'profile.dart';
import 'profile_repository.dart';

class ApiProfileRepository implements ProfileRepository {
  ApiProfileRepository(this._api);

  final ApiClient _api;

  // Retrieve profile information.
  @override
  Future<Profile> getProfile() async {
    final data = await _api.get('/profile/me');

    return Profile.fromJson(data as Map<String, dynamic>);
  }

  // Update profile information.
  @override
  Future<Profile> updateProfile(Map<String, dynamic> updates) async {
    final data = await _api.patch('/profile/me', data: updates);

    return Profile.fromJson(data as Map<String, dynamic>);
  }

  // Change password.
  @override
  Future<void> changePassword({
    required String currentPassword,
    required String newPassword,
  }) async {
    await _api.post(
      '/profile/change-password',
      data: {'current_password': currentPassword, 'new_password': newPassword},
    );
  }
}
