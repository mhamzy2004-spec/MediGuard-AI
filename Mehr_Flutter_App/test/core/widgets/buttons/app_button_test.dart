import 'package:flutter_test/flutter_test.dart';
import 'package:intelligent_medication_assistant/core/widgets/buttons/app_button.dart';
import 'package:material_ui/material_ui.dart';

import '../../../helpers/pump_app.dart';

void main() {
  testWidgets('calls onPressed when tapped', (tester) async {
    var taps = 0;
    await tester.pumpApp(AppButton(label: 'Log in', onPressed: () => taps++));

    await tester.tap(find.text('Log in'));
    expect(taps, 1);
  });

  testWidgets('loading shows a spinner, blocks taps and announces progress', (
    tester,
  ) async {
    var taps = 0;
    await tester.pumpApp(
      AppButton(label: 'Log in', isLoading: true, onPressed: () => taps++),
    );

    expect(find.byType(CircularProgressIndicator), findsOneWidget);
    expect(find.bySemanticsLabel('Log in, in progress'), findsOneWidget);
    await tester.tap(find.byType(FilledButton));
    expect(taps, 0);
  });

  testWidgets('never stretches wider than 440 on wide layouts', (tester) async {
    await tester.pumpApp(
      Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [AppButton(label: 'Save schedule', onPressed: () {})],
      ),
      width: 1280,
    );

    expect(tester.getSize(find.byType(FilledButton)).width, 440);
  });

  testWidgets('fills a phone-width column', (tester) async {
    await tester.pumpApp(
      Padding(
        padding: const EdgeInsets.all(20),
        child: AppButton(label: 'Save schedule', onPressed: () {}),
      ),
      width: 360,
    );

    expect(tester.getSize(find.byType(FilledButton)).width, 320);
  });

  testWidgets('is a single tappable node for screen readers', (tester) async {
    final semantics = tester.ensureSemantics();
    var taps = 0;
    await tester.pumpApp(AppButton(label: 'Log in', onPressed: () => taps++));

    expect(find.bySemanticsLabel('Log in'), findsOneWidget);
    tester.semantics.tap(find.semantics.byLabel('Log in'));
    expect(taps, 1);
    semantics.dispose();
  });
}
