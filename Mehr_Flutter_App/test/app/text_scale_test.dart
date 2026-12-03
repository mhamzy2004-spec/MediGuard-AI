import 'package:flutter_test/flutter_test.dart';
import 'package:intelligent_medication_assistant/core/config/demo_mode.dart';
import 'package:intelligent_medication_assistant/features/auth/presentation/providers/session_provider.dart';
import 'package:intelligent_medication_assistant/features/auth/presentation/screens/login_screen.dart';
import 'package:intelligent_medication_assistant/features/auth/presentation/screens/signup_screen.dart';
import 'package:intelligent_medication_assistant/features/dashboard/presentation/screens/dashboard_screen.dart';
import 'package:intelligent_medication_assistant/features/notifications/presentation/screens/notifications_screen.dart';
import 'package:intelligent_medication_assistant/features/schedule/presentation/screens/medication_calendar_screen.dart';
import 'package:material_ui/material_ui.dart';
import 'package:mocktail/mocktail.dart';

import '../features/auth/session_provider_test.dart'
    show MockAuthRepository, ayesha;
import '../helpers/pump_app.dart';

/// Every Batch B screen must survive 200% text on the smallest phone width
/// (ui_plan.md §9) without overflowing.
void main() {
  late MockAuthRepository repo;

  setUp(() {
    repo = MockAuthRepository();
    when(() => repo.sessionExpired).thenAnswer((_) => const Stream.empty());
    when(() => repo.restore()).thenAnswer((_) async => ayesha);
  });

  final screens = <String, Widget>{
    'login': const LoginScreen(),
    'signup': const SignupScreen(),
    'dashboard': const DashboardScreen(),
    'calendar': const MedicationCalendarScreen(),
    'notifications': const NotificationsScreen(),
  };

  for (final MapEntry(key: name, value: screen) in screens.entries) {
    testWidgets('$name fits at 360 wide with 200% text', (tester) async {
      await tester.pumpApp(
        screen,
        width: 360,
        height: 800,
        textScale: 2,
        overrides: [
          fixedClock,
          demoModeProvider.overrideWithValue(false),
          authRepositoryProvider.overrideWithValue(repo),
        ],
      );
      await tester.pumpAndSettle();

      final error = tester.takeException();
      expect(
        error,
        isNull,
        reason: error is FlutterError ? error.toStringDeep() : '$error',
      );
    });
  }
}
