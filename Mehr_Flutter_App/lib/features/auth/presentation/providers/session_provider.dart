import 'dart:async';

import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/config/demo_mode.dart';
import '../../../../core/network/api_client.dart';
import '../../../../core/storage/token_storage.dart';
import '../../data/api_auth_repository.dart';
import '../../data/auth_repository.dart';
import '../../data/demo_auth_repository.dart';
import '../../data/user.dart';

final authRepositoryProvider = Provider<AuthRepository>((ref) {
  if (ref.watch(demoModeProvider)) return DemoAuthRepository();

  return ApiAuthRepository(
    ref.watch(apiClientProvider),
    ref.watch(tokenStorageProvider),
  );
});

/// The signed-in user, or null (D-007).
/// The router redirects when the authentication state changes.
///
/// Registration creates an account without automatically signing in.
/// Login authenticates the user and updates the session state.
/// Errors are passed to the calling screen.
class SessionNotifier extends AsyncNotifier<User?> {
  AuthRepository get _repo => ref.read(authRepositoryProvider);

  @override
  Future<User?> build() async {
    final repo = ref.watch(authRepositoryProvider);

    final sub = repo.sessionExpired.listen(
      (_) => state = const AsyncData(null),
    );

    ref.onDispose(sub.cancel);

    return repo.restore();
  }

  // Login and establish an authenticated session.
  Future<void> login(String email, String password) async {
    final user = await _repo.login(email: email, password: password);

    state = AsyncData(user);
  }

  // Register a new account without automatic login.
  Future<void> register({
    required String fullName,
    required String email,
    required String password,
    required UserRole role,
  }) async {
    await _repo.register(
      fullName: fullName,
      email: email,
      password: password,
      role: role,
    );

    // The signup screen redirects the user to login.
    // No automatic login or JWT generation here.
  }

  // Clear the authentication token and session.
  Future<void> logout() async {
    await _repo.logout();

    state = const AsyncData(null);
  }
}

final sessionProvider = AsyncNotifierProvider<SessionNotifier, User?>(
  SessionNotifier.new,
);
