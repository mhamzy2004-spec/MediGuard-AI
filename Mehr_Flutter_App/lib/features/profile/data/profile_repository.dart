import 'profile.dart';

abstract class ProfileRepository {
  // Retrieve the current user's profile.
  Future<Profile> getProfile();

  // Update selected profile fields.
  Future<Profile> updateProfile(Map<String, dynamic> updates);

  // Change the current user's password.
  Future<void> changePassword({
    required String currentPassword,
    required String newPassword,
  });
}
