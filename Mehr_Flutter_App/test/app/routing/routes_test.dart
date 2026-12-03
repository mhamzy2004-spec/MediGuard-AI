import 'package:flutter_test/flutter_test.dart';
import 'package:intelligent_medication_assistant/app/routing/routes.dart';

/// Detail screens open inside the current tab (D-036), so the tab root of
/// any location must be found correctly.
void main() {
  test('tab root of top-level and nested locations', () {
    expect(Routes.tabRoot('/home'), '/home');
    expect(Routes.tabRoot('/schedule'), '/schedule');
    expect(Routes.tabRoot('/schedule/dose/20261203_norvasc_1400'), '/schedule');
    expect(Routes.tabRoot('/scan/review'), '/scan');
    expect(Routes.tabRoot('/cg/alerts'), '/cg/alerts');
    expect(Routes.tabRoot('/'), '/home');
  });

  test('detail paths are relative to the tab', () {
    expect(Routes.dose('x'), 'dose/x');
    expect(Routes.doseResult('x', 'taken'), 'dose/x/done?result=taken');
  });
}
