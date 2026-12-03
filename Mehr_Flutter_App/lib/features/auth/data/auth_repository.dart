import 'user.dart';

/// Account sign-in and registration. Throws `ApiException` with a
/// user-facing message on failure.
abstract interface class AuthRepository {
  /// The signed-in user from a stored session, or null.
  Future<User?> restore();

  Future<User> login({required String email, required String password});

  /// Creates an account. The backend does not sign the user in, so callers
  /// log in afterwards.
  Future<void> register({
    required String fullName,
    required String email,
    required String password,
    required UserRole role,
  });

  Future<void> logout();

  /// Fires when the server ends the session (expired token).
  Stream<void> get sessionExpired;
}
