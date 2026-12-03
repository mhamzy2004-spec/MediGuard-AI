import 'package:flutter_test/flutter_test.dart';
import 'package:intelligent_medication_assistant/features/reminders/presentation/dose_result.dart';
import 'package:intelligent_medication_assistant/features/reminders/presentation/widgets/dose_actions_panel.dart';
import 'package:intelligent_medication_assistant/features/schedule/data/demo_dose_repository.dart';
import 'package:intelligent_medication_assistant/features/schedule/data/dose.dart';
import 'package:intelligent_medication_assistant/features/schedule/presentation/providers/dose_providers.dart';
import 'package:material_ui/material_ui.dart';

import '../../helpers/pump_app.dart';

void main() {
  late DemoDoseRepository repo;
  late Dose dose;
  DoseResult? result;

  setUp(() async {
    repo = DemoDoseRepository(clock: () => testNow);
    dose = await repo.dose(
      DemoDoseRepository.idFor(testNow, 'norvasc', (14, 0)),
    );
    result = null;
  });

  Future<void> pump(WidgetTester tester, Dose dose) => tester.pumpApp(
    DoseActionsPanel(dose: dose, onDone: (r) => result = r),
    overrides: [doseRepositoryProvider.overrideWithValue(repo)],
  );

  testWidgets('Mark as taken records the dose', (tester) async {
    await pump(tester, dose);

    await tester.tap(find.text('Mark as taken'));
    await tester.pumpAndSettle();

    expect(result, DoseResult.taken);
    expect((await repo.dose(dose.id)).status, DoseStatus.taken);
  });

  testWidgets('Skip dose asks first; keeping the dose changes nothing', (
    tester,
  ) async {
    await pump(tester, dose);

    await tester.tap(find.text('Skip dose'));
    await tester.pumpAndSettle();
    expect(find.text('Skip this dose?'), findsOneWidget);

    await tester.tap(find.text('Keep dose'));
    await tester.pumpAndSettle();
    expect(result, isNull);

    await tester.tap(find.text('Skip dose'));
    await tester.pumpAndSettle();
    await tester.tap(find.widgetWithText(FilledButton, 'Skip dose'));
    await tester.pumpAndSettle();
    expect(result, DoseResult.skipped);
  });

  testWidgets('Remind later snoozes by the chosen delay', (tester) async {
    await pump(tester, dose);

    await tester.tap(find.text('Remind later'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('In 30 minutes'));
    await tester.pumpAndSettle();

    expect(result, DoseResult.snoozed);
    expect(
      (await repo.dose(dose.id)).snoozedUntil,
      testNow.add(const Duration(minutes: 30)),
    );
  });

  testWidgets('a dose with a response offers Undo instead', (tester) async {
    await repo.markTaken(dose.id);
    await pump(tester, await repo.dose(dose.id));

    expect(find.text('Mark as taken'), findsNothing);
    await tester.tap(find.text('Undo'));
    await tester.pumpAndSettle();
    expect((await repo.dose(dose.id)).status, DoseStatus.upcoming);
  });
}
