import 'package:flutter_test/flutter_test.dart';
import 'package:intelligent_medication_assistant/core/config/demo_mode.dart';
import 'package:intelligent_medication_assistant/core/network/api_exception.dart';
import 'package:intelligent_medication_assistant/features/auth/presentation/providers/session_provider.dart';
import 'package:intelligent_medication_assistant/features/auth/presentation/screens/login_screen.dart';
import 'package:material_ui/material_ui.dart';
import 'package:mocktail/mocktail.dart';

import '../../helpers/pump_app.dart';
import 'session_provider_test.dart' show MockAuthRepository;

void main() {
  late MockAuthRepository repo;

  setUp(() {
    repo = MockAuthRepository();
    when(() => repo.sessionExpired).thenAnswer((_) => const Stream.empty());
    when(() => repo.restore()).thenAnswer((_) async => null);
  });

  Future<void> pump(WidgetTester tester, {double width = 390}) =>
      tester.pumpApp(
        const LoginScreen(),
        width: width,
        height: 900,
        overrides: [
          authRepositoryProvider.overrideWithValue(repo),
          demoModeProvider.overrideWithValue(false),
        ],
      );

  testWidgets(
    'empty submit shows what to fill in, without calling the server',
    (tester) async {
      await pump(tester);

      await tester.tap(find.text('Log in'));
      await tester.pump();

      expect(find.text('Enter your email address'), findsOneWidget);
      expect(find.text('Enter your password'), findsOneWidget);
      verifyNever(
        () => repo.login(
          email: any(named: 'email'),
          password: any(named: 'password'),
        ),
      );
    },
  );

  testWidgets('wrong credentials show a plain explanation', (tester) async {
    when(
      () => repo.login(
        email: any(named: 'email'),
        password: any(named: 'password'),
      ),
    ).thenThrow(
      const ApiException(
        ApiErrorKind.unauthorized,
        'Invalid email or password',
      ),
    );
    await pump(tester);

    await tester.enterText(
      find.widgetWithText(TextFormField, 'Email'),
      'ayesha@example.com',
    );
    await tester.enterText(
      find.widgetWithText(TextFormField, 'Password'),
      'wrongpass',
    );
    await tester.tap(find.text('Log in'));
    await tester.pumpAndSettle();

    expect(find.textContaining("don't match"), findsOneWidget);
  });

  testWidgets('desktop width shows the brand panel beside the form', (
    tester,
  ) async {
    await pump(tester, width: 1280);

    expect(
      find.text('Your prescriptions, doses and reminders in one place.'),
      findsOneWidget,
    );
    expect(find.text('Welcome back'), findsOneWidget);
  });
}
