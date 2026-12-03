import 'auth_repository.dart';
import 'user.dart';

/// Demo sign-in (D-023): any email and password work and nothing leaves the
/// device. Used on web until the backend allows browser requests (G-04).
class DemoAuthRepository implements AuthRepository {
  User? _user;

  @override
  Stream<void> get sessionExpired => const Stream.empty();

  @override
  Future<User?> restore() async => _user;

  @override
  Future<User> login({required String email, required String password}) async {
    await Future<void>.delayed(const Duration(milliseconds: 400));
    return _user ??= User(
      id: 1,
      fullName: 'Ayesha Khan',
      email: email.trim(),
      role: UserRole.patient,
    );
  }

  @override
  Future<void> register({
    required String fullName,
    required String email,
    required String password,
    required UserRole role,
  }) async {
    _user = User(
      id: 1,
      fullName: fullName.trim(),
      email: email.trim(),
      role: role,
    );
  }

  @override
  Future<void> logout() async => _user = null;
}
