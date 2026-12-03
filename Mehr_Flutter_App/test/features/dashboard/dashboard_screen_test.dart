import 'package:flutter_test/flutter_test.dart';
import 'package:intelligent_medication_assistant/features/auth/presentation/providers/session_provider.dart';
import 'package:intelligent_medication_assistant/features/dashboard/presentation/screens/dashboard_screen.dart';
import 'package:material_ui/material_ui.dart';
import 'package:mocktail/mocktail.dart';

import '../../helpers/pump_app.dart';
import '../auth/session_provider_test.dart' show MockAuthRepository, ayesha;

void main() {
  late MockAuthRepository repo;

  setUp(() {
    repo = MockAuthRepository();
    when(() => repo.sessionExpired).thenAnswer((_) => const Stream.empty());
    when(() => repo.restore()).thenAnswer((_) async => ayesha);
  });

  Future<void> pump(WidgetTester tester, {double width = 390}) async {
    await tester.pumpApp(
      const DashboardScreen(),
      width: width,
      height: 1400,
      overrides: [fixedClock, authRepositoryProvider.overrideWithValue(repo)],
    );
    await tester.pumpAndSettle();
  }

  testWidgets('greets the user and leads with the next dose', (tester) async {
    await pump(tester);

    expect(find.text('Good afternoon, Ayesha'), findsOneWidget);
    expect(find.text('Thu, 3 Dec  ·  '), findsOneWidget);
    expect(find.bySemanticsLabel('Sample data. Show details'), findsOneWidget);
    expect(find.text('NEXT DOSE'), findsOneWidget);
    expect(find.text('Norvasc 5 mg'), findsOneWidget);
    expect(find.text('Mark as taken'), findsOneWidget);
    expect(find.text('View details'), findsOneWidget);
  });

  testWidgets('shows quiet progress, a short preview and one add action', (
    tester,
  ) async {
    await pump(tester);

    expect(find.bySemanticsLabel('Today: 2 of 5 doses taken'), findsOneWidget);
    expect(find.text('Coming up'), findsOneWidget);
    expect(find.text('View schedule'), findsOneWidget);
    expect(find.text('Add prescription'), findsOneWidget);
    // Exactly one filled (primary) button on Home.
    expect(find.byType(FilledButton), findsOneWidget);
  });

  testWidgets('bell announces the unread count', (tester) async {
    await pump(tester);

    expect(find.byTooltip('Notifications, 2 unread'), findsOneWidget);
  });

  testWidgets('desktop width places sections side by side without overflow', (
    tester,
  ) async {
    await pump(tester, width: 1280);

    expect(tester.takeException(), isNull);
    final next = tester.getTopLeft(find.text('NEXT DOSE'));
    final later = tester.getTopLeft(find.text('Coming up'));
    expect(later.dx, greaterThan(next.dx));
  });

  testWidgets('Mark as taken on Home records the dose locally with Undo', (
    tester,
  ) async {
    await pump(tester);

    await tester.tap(find.text('Mark as taken'));
    await tester.pumpAndSettle();

    expect(
      find.text('Norvasc 5 mg marked as taken. Saved on this device.'),
      findsOneWidget,
    );
    expect(find.text('Undo'), findsOneWidget);
    expect(find.bySemanticsLabel('Today: 3 of 5 doses taken'), findsOneWidget);
  });
}
