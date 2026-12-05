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
  if (ref.watch(demoModeProvider)) {
    return DemoAuthRepository();
  }

  return ApiAuthRepository(
    ref.watch(apiClientProvider),
    ref.watch(tokenStorageProvider),
  );
});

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

  // Register without automatically logging in.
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
  }

  // Synchronize updated profile information
  // without reloading the authentication session.
  void updateUserProfile({required int userId, required String fullName}) {
    final currentUser = state.value;

    if (currentUser == null || currentUser.id != userId) {
      return;
    }

    if (currentUser.fullName == fullName) {
      return;
    }

    state = AsyncData(
      User(
        id: currentUser.id,
        fullName: fullName,
        email: currentUser.email,
        role: currentUser.role,
      ),
    );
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
