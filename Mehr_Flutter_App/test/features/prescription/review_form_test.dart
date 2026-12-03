import 'dart:typed_data';

import 'package:flutter_test/flutter_test.dart';
import 'package:intelligent_medication_assistant/features/prescription/data/demo_prescription_repository.dart';
import 'package:intelligent_medication_assistant/features/prescription/presentation/providers/scan_providers.dart';
import 'package:intelligent_medication_assistant/features/prescription/presentation/widgets/review_form.dart';
import 'package:material_ui/material_ui.dart';

import '../../helpers/pump_app.dart';

void main() {
  late DemoPrescriptionRepository repo;

  setUp(() => repo = DemoPrescriptionRepository());

  Future<void> pump(WidgetTester tester, {double width = 390}) async {
    final extracted = (await tester.runAsync(
      () => repo.extract(Uint8List(0)),
    ))!;
    await tester.pumpApp(
      ReviewForm(photo: Uint8List(0), extracted: extracted),
      width: width,
      height: 2400,
      overrides: [prescriptionRepositoryProvider.overrideWithValue(repo)],
    );
  }

  Future<void> tick(WidgetTester tester) async {
    await tester.ensureVisible(find.byType(CheckboxListTile));
    await tester.pumpAndSettle();
    await tester.tap(find.byType(CheckboxListTile));
    await tester.pump();
  }

  FilledButton confirmButton(WidgetTester tester) =>
      tester.widget<FilledButton>(
        find.widgetWithText(FilledButton, 'Confirm prescription'),
      );

  testWidgets('every medicine is editable and uncertain values are flagged', (
    tester,
  ) async {
    await pump(tester);

    expect(find.text('Medicine 1'), findsOneWidget);
    expect(find.text('Medicine 2'), findsOneWidget);
    // Glucophage: timing (70%) and missing duration. Concor: name (62%) and duration (58%).
    expect(find.text('Check this value'), findsNWidgets(4));
    expect(find.text('Please check the extracted details'), findsOneWidget);
  });

  testWidgets('editing a flagged value clears its flag', (tester) async {
    await pump(tester);

    await tester.enterText(
      find.widgetWithText(TextFormField, 'Concor'),
      'Concor Cor',
    );
    await tester.pump();

    expect(find.text('Check this value'), findsNWidgets(3));
  });

  testWidgets('Confirm stays disabled until the patient ticks the check', (
    tester,
  ) async {
    await pump(tester);
    expect(confirmButton(tester).onPressed, isNull);

    await tick(tester);
    expect(confirmButton(tester).onPressed, isNotNull);
  });

  testWidgets('missing required values block saving; nothing is guessed', (
    tester,
  ) async {
    await pump(tester);
    await tick(tester);

    await tester.tap(find.text('Confirm prescription'));
    await tester.pumpAndSettle();

    expect(find.text('Enter how long to take it'), findsOneWidget);
    expect(repo.submitted, isEmpty);
  });

  testWidgets('removing and adding medicines', (tester) async {
    await pump(tester);

    await tester.tap(find.byTooltip('Remove medicine 2'));
    await tester.pump();
    expect(find.text('Medicine 2'), findsNothing);
    expect(
      find.byTooltip('Remove medicine 1'),
      findsNothing,
    ); // At least one stays.

    await tester.tap(find.text('Add another medicine'));
    await tester.pump();
    expect(find.text('Medicine 2'), findsOneWidget);
  });
}
