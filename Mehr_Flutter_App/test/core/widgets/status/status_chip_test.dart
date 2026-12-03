import 'package:flutter_test/flutter_test.dart';
import 'package:intelligent_medication_assistant/core/widgets/status/status_chip.dart';
import 'package:intelligent_medication_assistant/core/widgets/status/status_kind.dart';

import '../../../helpers/pump_app.dart';

void main() {
  for (final kind in StatusKind.values) {
    testWidgets('${kind.name} shows icon, label and a status announcement', (
      tester,
    ) async {
      await tester.pumpApp(StatusChip(kind));

      expect(find.text(kind.label), findsOneWidget);
      expect(find.byIcon(kind.icon), findsOneWidget);
      expect(find.bySemanticsLabel('Status: ${kind.label}'), findsOneWidget);
    });
  }

  testWidgets('custom label overrides the default', (tester) async {
    await tester.pumpApp(
      const StatusChip(StatusKind.taken, label: 'Taken at 08:05'),
    );

    expect(find.text('Taken at 08:05'), findsOneWidget);
  });

  testWidgets('renders in dark mode', (tester) async {
    await tester.pumpApp(const StatusChip(StatusKind.missed), dark: true);

    expect(find.text('Missed'), findsOneWidget);
  });
}
