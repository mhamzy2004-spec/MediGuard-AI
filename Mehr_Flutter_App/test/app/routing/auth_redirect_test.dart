import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:intelligent_medication_assistant/app/routing/auth_redirect.dart';
import 'package:intelligent_medication_assistant/app/routing/routes.dart';
import 'package:intelligent_medication_assistant/features/auth/data/user.dart';

const _patient = User(
  id: 1,
  fullName: 'Ayesha Khan',
  email: 'a@example.com',
  role: UserRole.patient,
);
const _caregiver = User(
  id: 2,
  fullName: 'Bilal Khan',
  email: 'b@example.com',
  role: UserRole.caregiver,
);

void main() {
  test('while restoring, everything waits on the starting screen', () {
    const loading = AsyncLoading<User?>();
    expect(authRedirect(loading, Routes.home), Routes.starting);
    expect(authRedirect(loading, Routes.starting), isNull);
  });

  test('restore failure stays on the starting screen to offer a retry', () {
    final error = AsyncError<User?>(Exception('offline'), StackTrace.empty);
    expect(authRedirect(error, Routes.starting), isNull);
  });

  test('signed out goes to login but may open sign-up', () {
    const out = AsyncData<User?>(null);
    expect(authRedirect(out, Routes.home), Routes.login);
    expect(authRedirect(out, Routes.starting), Routes.login);
    expect(authRedirect(out, Routes.signup), isNull);
    expect(authRedirect(out, Routes.login), isNull);
  });

  test('signed in leaves auth screens for the role home', () {
    expect(authRedirect(const AsyncData(_patient), Routes.login), Routes.home);
    expect(
      authRedirect(const AsyncData(_caregiver), Routes.starting),
      Routes.caregiverHome,
    );
    expect(authRedirect(const AsyncData(_patient), Routes.schedule), isNull);
  });
}
