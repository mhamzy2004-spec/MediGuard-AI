import 'dart:async';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:intelligent_medication_assistant/core/network/api_exception.dart';
import 'package:intelligent_medication_assistant/features/auth/data/auth_repository.dart';
import 'package:intelligent_medication_assistant/features/auth/data/user.dart';
import 'package:intelligent_medication_assistant/features/auth/presentation/providers/session_provider.dart';
import 'package:mocktail/mocktail.dart';

class MockAuthRepository extends Mock implements AuthRepository {}

const ayesha = User(
  id: 1,
  fullName: 'Ayesha Khan',
  email: 'ayesha@example.com',
  role: UserRole.patient,
);

void main() {
  late MockAuthRepository repo;
  late StreamController<void> expired;
  late ProviderContainer container;

  setUpAll(() => registerFallbackValue(UserRole.patient));

  setUp(() {
    repo = MockAuthRepository();
    expired = StreamController<void>.broadcast();
    when(() => repo.sessionExpired).thenAnswer((_) => expired.stream);
    when(() => repo.restore()).thenAnswer((_) async => null);
    container = ProviderContainer(
      retry: (_, _) => null,
      overrides: [authRepositoryProvider.overrideWithValue(repo)],
    );
    addTearDown(container.dispose);
    addTearDown(expired.close);
  });

  test('restores a saved session', () async {
    when(() => repo.restore()).thenAnswer((_) async => ayesha);
    expect(await container.read(sessionProvider.future), ayesha);
  });

  test(
    'login stores the user; a failed login leaves the state alone',
    () async {
      await container.read(sessionProvider.future);
      when(() => repo.login(email: 'bad@example.com', password: 'x'))
          .thenThrow(const ApiException(ApiErrorKind.unauthorized, 'Invalid'));
      when(() => repo.login(email: 'ayesha@example.com', password: 'secret123'))
          .thenAnswer((_) async => ayesha);
      final notifier = container.read(sessionProvider.notifier);

      await expectLater(
        notifier.login('bad@example.com', 'x'),
        throwsA(isA<ApiException>()),
      );
      expect(container.read(sessionProvider).value, isNull);

      await notifier.login('ayesha@example.com', 'secret123');
      expect(container.read(sessionProvider).value, ayesha);
    },
  );

  test('register creates the account then logs in', () async {
    await container.read(sessionProvider.future);
    when(
      () => repo.register(
        fullName: any(named: 'fullName'),
        email: any(named: 'email'),
        password: any(named: 'password'),
        role: any(named: 'role'),
      ),
    ).thenAnswer((_) async {});
    when(() => repo.login(email: 'ayesha@example.com', password: 'secret123'))
        .thenAnswer((_) async => ayesha);

    await container
        .read(sessionProvider.notifier)
        .register(
          fullName: 'Ayesha Khan',
          email: 'ayesha@example.com',
          password: 'secret123',
          role: UserRole.patient,
        );

    expect(container.read(sessionProvider).value, ayesha);
    verify(
      () => repo.register(
        fullName: 'Ayesha Khan',
        email: 'ayesha@example.com',
        password: 'secret123',
        role: UserRole.patient,
      ),
    ).called(1);
  });

  test('an expired token signs the user out', () async {
    when(() => repo.restore()).thenAnswer((_) async => ayesha);
    await container.read(sessionProvider.future);

    expired.add(null);
    await Future<void>.delayed(Duration.zero);

    expect(container.read(sessionProvider).value, isNull);
  });

  test('logout clears the session', () async {
    when(() => repo.restore()).thenAnswer((_) async => ayesha);
    when(() => repo.logout()).thenAnswer((_) async {});
    await container.read(sessionProvider.future);

    await container.read(sessionProvider.notifier).logout();

    expect(container.read(sessionProvider).value, isNull);
  });
}
