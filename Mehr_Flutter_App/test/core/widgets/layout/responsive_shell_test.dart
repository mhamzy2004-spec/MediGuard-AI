import 'package:flutter_test/flutter_test.dart';
import 'package:intelligent_medication_assistant/app/routing/nav_items.dart';
import 'package:intelligent_medication_assistant/core/widgets/layout/responsive_shell.dart';
import 'package:material_ui/material_ui.dart';

import '../../../helpers/pump_app.dart';

Widget _shell({ValueChanged<int>? onSelected}) => ResponsiveShell(
  items: NavItems.patient,
  selectedIndex: 0,
  onSelected: onSelected ?? (_) {},
  child: const Text('content'),
);

void main() {
  testWidgets('phone width uses a bottom navigation bar', (tester) async {
    await tester.pumpApp(_shell(), width: 390);

    expect(find.byType(NavigationBar), findsOneWidget);
    expect(find.byType(NavigationRail), findsNothing);
  });

  testWidgets('tablet width uses a labelled rail', (tester) async {
    await tester.pumpApp(_shell(), width: 820, height: 1180);

    final rail = tester.widget<NavigationRail>(find.byType(NavigationRail));
    expect(rail.extended, isFalse);
    expect(rail.labelType, NavigationRailLabelType.all);
    expect(find.text('MediGuard AI'), findsNothing);
  });

  testWidgets('desktop width uses an extended rail with the app name', (
    tester,
  ) async {
    await tester.pumpApp(_shell(), width: 1280, height: 900);

    expect(
      tester.widget<NavigationRail>(find.byType(NavigationRail)).extended,
      isTrue,
    );
    expect(find.text('MediGuard AI'), findsOneWidget);
    expect(find.bySemanticsLabel('MediGuard AI logo'), findsOneWidget);
  });

  testWidgets('shows the four patient tabs and reports selection', (
    tester,
  ) async {
    int? selected;
    await tester.pumpApp(_shell(onSelected: (i) => selected = i));

    for (final label in ['Home', 'Schedule', 'Scan', 'Profile']) {
      expect(find.text(label), findsOneWidget);
    }
    await tester.tap(find.text('Scan'));
    expect(selected, 2);
  });
}
