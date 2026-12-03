import '../../../core/network/api_client.dart';
import '../../../core/network/api_exception.dart';
import '../../../core/storage/token_storage.dart';
import 'auth_repository.dart';
import 'user.dart';

/// [AuthRepository] backed by the FastAPI `/auth` routes.
class ApiAuthRepository implements AuthRepository {
  ApiAuthRepository(this._api, this._tokens);

  final ApiClient _api;
  final TokenStorage _tokens;

  @override
  Stream<void> get sessionExpired => _api.unauthorized;

  @override
  Future<User?> restore() async {
    if (await _tokens.read() == null) return null;
    try {
      return await _me();
    } on ApiException catch (e) {
      if (e.kind == ApiErrorKind.unauthorized) return null;
      rethrow;
    }
  }

  @override
  Future<User> login({required String email, required String password}) async {
    final data = await _api.post(
      '/auth/login',
      data: {'email': email.trim(), 'password': password},
    ) as Map<String, dynamic>;
    await _tokens.write(data['access_token'] as String);
    return _me();
  }

  @override
  Future<void> register({
    required String fullName,
    required String email,
    required String password,
    required UserRole role,
  }) async {
    await _api.post(
      '/auth/register',
      data: {
        'full_name': fullName.trim(),
        'email': email.trim(),
        'password': password,
        'role': role.name,
      },
    );
  }

  @override
  Future<void> logout() => _tokens.clear();

  Future<User> _me() async =>
      User.fromJson(await _api.get('/auth/me') as Map<String, dynamic>);
}
